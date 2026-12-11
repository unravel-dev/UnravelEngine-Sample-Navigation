using System;
using System.Collections.Generic;
using System.Diagnostics;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>How the horde's monsters are made and drawn; M switches between them while the game runs.</summary>
    public enum HordeMode
    {
        /// <summary>A NavGroup walks them, and one Graphics.DrawMeshInstanced call a pack draws them: no entities.</summary>
        GroupInstanced,
        /// <summary>A NavGroup walks them, and the script moves an entity per monster to where its member stands.</summary>
        GroupEntities,
        /// <summary>An entity per monster with a Nav Agent component: the engine walks and moves each one.</summary>
        Agents,
    }

    /// <summary>
    /// The monsters of the Crypt: a pack waits at each of the horde's children, its camps. A pack wakes when the hero
    /// comes near its camp, chases the hero and gathers round it, and walks home when the hero is far from the camp.
    /// Space strikes the monsters round the hero: the nearest fall and come back at their camp later, the others are
    /// pushed away. M switches how the monsters are made and drawn, keeping where they stand, so the cost of each way
    /// shows on the HUD.
    /// </summary>
    public class Horde : ScriptComponent
    {
        [Tooltip("The model a monster is drawn with: an entity whose first child has the model. It waits under the ground until play copies it.")]
        public Entity template;

        [Tooltip("How many monsters wait at each camp.")]
        public int perCamp = 50;

        [Tooltip("How far from its camp a monster waits, in meters.")]
        public float campRadius = 5.0f;

        [Tooltip("A pack wakes when the hero comes within this many meters of its camp.")]
        public float wakeRadius = 20.0f;

        [Tooltip("A pack goes home when the hero is farther than this many meters from its camp.")]
        public float leashRadius = 40.0f;

        [Tooltip("Meters per second.")]
        public float speed = 4.5f;

        [Tooltip("How near the hero a chasing monster stops, in meters.")]
        public float reach = 1.2f;

        [Tooltip("Monsters within this many meters of the hero fall to a strike.")]
        public float strikeRadius = 3.0f;

        [Tooltip("Monsters within this many meters of the hero, and not fallen, are pushed away by a strike.")]
        public float pushRadius = 6.0f;

        [Tooltip("Seconds after it fell before a monster comes back at its camp.")]
        public float respawnSeconds = 10.0f;

        [Tooltip("The ring that flashes round the hero on a strike; it waits under the ground.")]
        public Entity strikeRing;

        [Tooltip("The mode play starts in.")]
        public HordeMode mode = HordeMode.GroupInstanced;

        /// <summary>The horde of the loaded Crypt, for the HUD; null without one.</summary>
        public static Horde current { get; private set; }

        /// <summary>The monsters standing.</summary>
        public int aliveCount { get; private set; }

        /// <summary>Every monster the camps hold.</summary>
        public int totalCount => packs.Count * perCamp;

        /// <summary>How many packs the horde has.</summary>
        public int packCount => packs.Count;

        /// <summary>The packs that chase the hero.</summary>
        public int chasingCount { get; private set; }

        /// <summary>The monsters fallen to strikes since the Crypt loaded.</summary>
        public int slainCount { get; private set; }

        /// <summary>The entities the monsters take in the current mode.</summary>
        public int entityCount { get; private set; }

        /// <summary>What this script's update took, in milliseconds, averaged over the last half second.</summary>
        public float updateMilliseconds { get; private set; }

        /// <summary>A frame's time, in milliseconds, averaged over the last half second.</summary>
        public float frameMilliseconds { get; private set; }

        private sealed class MonsterPack
        {
            public Vector3 camp;
            public bool isChasing;
            /// <summary>Whether its monsters were placed: they wait for the mesh under the camp.</summary>
            public bool isFilled;
            /// <summary>Whether the monster of each number stands: its member number in a group, its slot otherwise.</summary>
            public bool[] alive;
            public NavGroup group;
            /// <summary>Per number: the entity of a monster (GroupEntities and Agents), its agent (Agents).</summary>
            public Entity[] entities;
            public NavAgentComponent[] agents;
            public Vector3[] positions;
            public Vector3[] velocities;
            public Matrix4x4[] matrices;
            public Matrix4x4[] previous;
            public Matrix4x4[] drawn;
            public Matrix4x4[] drawnPrevious;
            public bool[] hasPrevious;
            /// <summary>The way each monster last faced while it walked.</summary>
            public Quaternion[] headings;
        }

        private struct Respawn
        {
            public MonsterPack pack;
            public float time;
        }

        private readonly List<MonsterPack> packs = new List<MonsterPack>();
        private readonly List<Respawn> respawns = new List<Respawn>();
        private readonly Stopwatch watch = new Stopwatch();
        private Mesh bodyMesh;
        private Material bodyMaterial;
        private Vector3 bodyOffset;
        private Vector3 bodyScale = Vector3.one;
        private float nextOrders;
        private float ringTime = -1.0f;
        private float sampleTime;
        private float sampleFrames;
        private float sampleUpdate;
        private int sampleCount;

        public override void OnStart()
        {
            current = this;
            if (!ReadTemplate())
            {
                return;
            }
            foreach (var child in transform.children)
            {
                if (child != template && child != strikeRing)
                {
                    packs.Add(MakePack(child.transform.position));
                }
            }
        }

        public override void OnUpdate()
        {
            watch.Restart();
            if (Input.IsPressed(KeyCode.M))
            {
                NextMode();
            }
            if (Input.IsPressed(KeyCode.Space))
            {
                Strike();
            }
            FillCamps();
            GiveOrders();
            BringBackFallen();
            ShowMonsters();
            FadeStrikeRing();
            watch.Stop();
            float milliseconds = (float)watch.Elapsed.TotalMilliseconds;
            Profiler.AddRecord("Navigation Sample/Horde", milliseconds);
            Measure(milliseconds);
        }

        public override void OnDestroy()
        {
            if (current == this)
            {
                current = null;
            }
            foreach (var pack in packs)
            {
                Clear(pack);
            }
            packs.Clear();
        }

        /// <summary>Switches to the next way of making and drawing the monsters; they stay where they stand.</summary>
        public void NextMode()
        {
            var standing = new List<List<Vector3>>();
            foreach (var pack in packs)
            {
                standing.Add(ReadStanding(pack));
                Clear(pack);
            }
            mode = (HordeMode)(((int)mode + 1) % 3);
            for (int p = 0; p < packs.Count; ++p)
            {
                Begin(packs[p]);
                foreach (var position in standing[p])
                {
                    Spawn(packs[p], position);
                }
                if (packs[p].isChasing)
                {
                    Chase(packs[p]);
                }
            }
        }

        /// <summary>The monsters within Strike Radius of the hero fall; those within Push Radius are pushed away.</summary>
        public void Strike()
        {
            var hero = Hero.current;
            if (hero == null)
            {
                return;
            }
            Vector3 center = hero.transform.position;
            foreach (var pack in packs)
            {
                ReadPositions(pack);
                for (int i = 0; i < perCamp; ++i)
                {
                    if (!pack.alive[i])
                    {
                        continue;
                    }
                    Vector3 away = pack.positions[i] - center;
                    away.y = 0.0f;
                    float distance = away.magnitude;
                    if (distance <= strikeRadius)
                    {
                        Fall(pack, i);
                    }
                    else if (distance <= pushRadius)
                    {
                        Push(pack, i, away / distance * (pushRadius - distance));
                    }
                }
            }
            if (strikeRing)
            {
                strikeRing.transform.position = center + new Vector3(0.0f, 0.05f, 0.0f);
                ringTime = 0.0f;
            }
        }

        // --- the packs ----------------------------------------------------------------------------------------------

        private MonsterPack MakePack(Vector3 camp)
        {
            var pack = new MonsterPack
            {
                camp = camp,
                alive = new bool[perCamp],
                positions = new Vector3[perCamp],
                velocities = new Vector3[perCamp],
                matrices = new Matrix4x4[perCamp],
                previous = new Matrix4x4[perCamp],
                drawn = new Matrix4x4[perCamp],
                drawnPrevious = new Matrix4x4[perCamp],
                hasPrevious = new bool[perCamp],
                headings = new Quaternion[perCamp],
            };
            Begin(pack);
            return pack;
        }

        /// <summary>Makes what the current mode keeps for a pack: its group, or room for its entities.</summary>
        private void Begin(MonsterPack pack)
        {
            Array.Clear(pack.alive, 0, perCamp);
            Array.Clear(pack.hasPrevious, 0, perCamp);
            if (mode == HordeMode.Agents)
            {
                pack.agents = new NavAgentComponent[perCamp];
            }
            else
            {
                pack.group = new NavGroup(perCamp) { speed = speed, radius = 0.35f };
            }
            if (mode != HordeMode.GroupInstanced)
            {
                pack.entities = new Entity[perCamp];
            }
        }

        /// <summary>Takes away every monster of a pack and what its mode kept.</summary>
        private void Clear(MonsterPack pack)
        {
            if (pack.entities != null)
            {
                foreach (var entity in pack.entities)
                {
                    if (entity)
                    {
                        Scene.DestroyEntity(entity);
                        --entityCount;
                    }
                }
            }
            for (int i = 0; i < perCamp; ++i)
            {
                if (pack.alive[i])
                {
                    --aliveCount;
                }
            }
            pack.group?.Dispose();
            pack.group = null;
            pack.entities = null;
            pack.agents = null;
            Array.Clear(pack.alive, 0, perCamp);
        }

        /// <summary>Adds a monster to a pack at a point of the mesh, in the current mode.</summary>
        private void Spawn(MonsterPack pack, Vector3 position)
        {
            int number = -1;
            if (pack.group != null)
            {
                number = pack.group.Add(position);
            }
            else
            {
                number = Array.IndexOf(pack.alive, false);
            }
            if (number < 0)
            {
                return;
            }
            pack.alive[number] = true;
            pack.hasPrevious[number] = false;
            pack.headings[number] = Quaternion.identity;
            ++aliveCount;
            if (pack.entities == null)
            {
                return;
            }
            var body = Scene.CloneEntity(template);
            body.transform.position = position;
            pack.entities[number] = body;
            ++entityCount;
            if (mode == HordeMode.Agents)
            {
                var agent = body.AddComponent<NavAgentComponent>();
                agent.radius = 0.35f;
                agent.speed = speed;
                agent.turnSpeed = 720.0f;
                agent.Warp(position);
                pack.agents[number] = agent;
            }
        }

        /// <summary>Where each standing monster of a pack is.</summary>
        private List<Vector3> ReadStanding(MonsterPack pack)
        {
            ReadPositions(pack);
            var standing = new List<Vector3>();
            for (int i = 0; i < perCamp; ++i)
            {
                if (pack.alive[i])
                {
                    standing.Add(pack.positions[i]);
                }
            }
            return standing;
        }

        /// <summary>Fills the pack's positions and velocities for its standing monsters.</summary>
        private void ReadPositions(MonsterPack pack)
        {
            if (pack.group != null)
            {
                pack.group.GetPositions(pack.positions);
                pack.group.GetVelocities(pack.velocities);
                return;
            }
            for (int i = 0; i < perCamp; ++i)
            {
                if (pack.alive[i] && pack.agents[i] != null)
                {
                    pack.positions[i] = pack.entities[i].transform.position;
                    pack.velocities[i] = pack.agents[i].velocity;
                }
            }
        }

        private void Fall(MonsterPack pack, int number)
        {
            pack.alive[number] = false;
            --aliveCount;
            ++slainCount;
            if (pack.group != null)
            {
                pack.group.Remove(number);
            }
            if (pack.entities != null && pack.entities[number])
            {
                Scene.DestroyEntity(pack.entities[number]);
                pack.entities[number] = default;
                --entityCount;
            }
            if (pack.agents != null)
            {
                pack.agents[number] = null;
            }
            respawns.Add(new Respawn { pack = pack, time = Time.time + respawnSeconds });
        }

        private void Push(MonsterPack pack, int number, Vector3 displacement)
        {
            if (pack.group != null)
            {
                pack.group.Push(number, displacement);
            }
            else
            {
                pack.agents[number]?.Push(displacement);
            }
        }

        /// <summary>
        /// Places the monsters of each camp once the mesh under it is in: the Crypt loads while the game plays, and
        /// its tiles join the mesh over the frames after it.
        /// </summary>
        private void FillCamps()
        {
            foreach (var pack in packs)
            {
                if (pack.isFilled || !Navigation.SamplePosition(pack.camp, campRadius).HasValue)
                {
                    continue;
                }
                pack.isFilled = true;
                for (int i = 0; i < perCamp; ++i)
                {
                    var start = Navigation.RandomPoint(pack.camp, campRadius);
                    if (start.HasValue)
                    {
                        Spawn(pack, start.Value);
                    }
                }
                if (pack.isChasing)
                {
                    Chase(pack);
                }
            }
        }

        // --- orders -------------------------------------------------------------------------------------------------

        /// <summary>A few times a second: wakes the packs the hero came near, and sends home those it left far behind.</summary>
        private void GiveOrders()
        {
            var hero = Hero.current;
            if (hero == null || Time.time < nextOrders)
            {
                return;
            }
            nextOrders = Time.time + 0.2f;
            Vector3 at = hero.transform.position;
            int chasing = 0;
            foreach (var pack in packs)
            {
                float distance = FlatDistance(at, pack.camp);
                if (!pack.isChasing && distance <= wakeRadius)
                {
                    pack.isChasing = true;
                    Chase(pack);
                }
                else if (pack.isChasing && distance > leashRadius)
                {
                    pack.isChasing = false;
                    GoHome(pack);
                }
                chasing += pack.isChasing ? 1 : 0;
            }
            chasingCount = chasing;
        }

        private void Chase(MonsterPack pack)
        {
            var hero = Hero.current;
            if (hero == null)
            {
                return;
            }
            if (pack.group != null)
            {
                pack.group.Follow(hero.owner, reach);
                return;
            }
            for (int i = 0; i < perCamp; ++i)
            {
                if (pack.alive[i])
                {
                    pack.agents[i].Follow(hero.owner, reach);
                }
            }
        }

        private void GoHome(MonsterPack pack)
        {
            for (int i = 0; i < perCamp; ++i)
            {
                if (!pack.alive[i])
                {
                    continue;
                }
                var home = Navigation.RandomPoint(pack.camp, campRadius);
                Vector3 point = home.HasValue ? home.Value : pack.camp;
                if (pack.group != null)
                {
                    pack.group.SetDestination(i, point);
                }
                else
                {
                    pack.agents[i].SetDestination(point);
                }
            }
        }

        /// <summary>Brings back the fallen whose time came, at their camp; a pack that chases sends them after the hero.</summary>
        private void BringBackFallen()
        {
            for (int i = respawns.Count - 1; i >= 0; --i)
            {
                var due = respawns[i];
                if (Time.time < due.time)
                {
                    continue;
                }
                respawns.RemoveAt(i);
                if (!packs.Contains(due.pack))
                {
                    continue;
                }
                var start = Navigation.RandomPoint(due.pack.camp, campRadius);
                if (!start.HasValue)
                {
                    continue;
                }
                Spawn(due.pack, start.Value);
                if (due.pack.isChasing)
                {
                    Chase(due.pack);
                }
            }
        }

        // --- drawing ------------------------------------------------------------------------------------------------

        /// <summary>Puts the monsters where their members stand: entities moved, or one instanced draw a pack.</summary>
        private void ShowMonsters()
        {
            if (mode == HordeMode.Agents)
            {
                return;
            }
            foreach (var pack in packs)
            {
                pack.group.GetPositions(pack.positions);
                pack.group.GetVelocities(pack.velocities);
                if (mode == HordeMode.GroupEntities)
                {
                    MoveEntities(pack);
                }
                else
                {
                    DrawInstances(pack);
                }
            }
        }

        private void MoveEntities(MonsterPack pack)
        {
            for (int i = 0; i < perCamp; ++i)
            {
                var entity = pack.entities[i];
                if (!pack.alive[i] || !entity)
                {
                    continue;
                }
                entity.transform.position = pack.positions[i];
                Vector3 heading = pack.velocities[i];
                heading.y = 0.0f;
                if (heading.magnitude > 0.2f)
                {
                    entity.transform.rotation = Quaternion.LookRotation(heading);
                }
            }
        }

        private void DrawInstances(MonsterPack pack)
        {
            if (bodyMesh == null)
            {
                return;
            }
            int count = 0;
            for (int i = 0; i < perCamp; ++i)
            {
                if (!pack.alive[i])
                {
                    continue;
                }
                Vector3 heading = pack.velocities[i];
                heading.y = 0.0f;
                if (heading.magnitude > 0.2f)
                {
                    pack.headings[i] = Quaternion.LookRotation(heading);
                }
                Quaternion rotation = pack.headings[i];
                var matrix = Matrix4x4.TRS(pack.positions[i] + rotation * bodyOffset, rotation, bodyScale);
                pack.previous[i] = pack.hasPrevious[i] ? pack.matrices[i] : matrix;
                pack.matrices[i] = matrix;
                pack.hasPrevious[i] = true;
                pack.drawn[count] = matrix;
                pack.drawnPrevious[count] = pack.previous[i];
                ++count;
            }
            if (count > 0)
            {
                Graphics.DrawMeshInstanced(bodyMesh, bodyMaterial,
                                           new ReadOnlySpan<Matrix4x4>(pack.drawn, 0, count),
                                           new ReadOnlySpan<Matrix4x4>(pack.drawnPrevious, 0, count));
            }
        }

        private void FadeStrikeRing()
        {
            if (!strikeRing || ringTime < 0.0f)
            {
                return;
            }
            ringTime += Time.deltaTime;
            const float duration = 0.25f;
            if (ringTime >= duration)
            {
                strikeRing.transform.position = new Vector3(0.0f, -100.0f, 0.0f);
                ringTime = -1.0f;
                return;
            }
            float size = pushRadius * 2.0f * Mathf.Lerp(0.4f, 1.0f, ringTime / duration);
            strikeRing.transform.localScale = new Vector3(size, 0.04f, size);
        }

        // --- the rest -----------------------------------------------------------------------------------------------

        /// <summary>Reads the mesh, material, offset and size of the template's model, for drawing without entities.</summary>
        private bool ReadTemplate()
        {
            if (!template)
            {
                Log.Error("The horde needs a template to draw its monsters with.");
                return false;
            }
            foreach (var child in template.transform.children)
            {
                var model = child.GetComponent<ModelComponent>();
                if (model == null)
                {
                    continue;
                }
                bodyMesh = model.mesh;
                bodyMaterial = model.GetSharedMaterial();
                bodyOffset = child.transform.localPosition;
                bodyScale = child.transform.localScale;
                return true;
            }
            Log.Error("The horde's template needs a child with a model.");
            return false;
        }

        /// <summary>Averages this script's time and the frame's over half a second.</summary>
        private void Measure(float milliseconds)
        {
            sampleTime += Time.unscaledDeltaTime;
            sampleFrames += Time.unscaledDeltaTime * 1000.0f;
            sampleUpdate += milliseconds;
            ++sampleCount;
            if (sampleTime < 0.5f)
            {
                return;
            }
            frameMilliseconds = sampleFrames / sampleCount;
            updateMilliseconds = sampleUpdate / sampleCount;
            sampleTime = 0.0f;
            sampleFrames = 0.0f;
            sampleUpdate = 0.0f;
            sampleCount = 0;
        }

        private static float FlatDistance(Vector3 a, Vector3 b)
        {
            Vector3 offset = a - b;
            offset.y = 0.0f;
            return offset.magnitude;
        }
    }
}
