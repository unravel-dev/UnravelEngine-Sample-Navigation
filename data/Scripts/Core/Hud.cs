using System.Collections.Generic;
using System.Globalization;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Drives the HUD document (data model "hud"): the card of the station the hero is at, what the hero's last path
    /// search found, the Crypt's horde while it is loaded, and the controls. Number keys put the hero at a station, 0
    /// back on the plaza; on a touch screen the bar at the bottom does the same, sends the pack, and strikes and
    /// switches the horde's mode in the Crypt.
    /// </summary>
    public class Hud : ScriptComponent
    {
        /// <summary>The values the markup reads.</summary>
        public class HudModel
        {
            public bool touch;
            public bool helpOpen;
            public bool hasStation;
            public string title = "";
            public string description = "";
            public string tryText = "";
            public bool hasPath;
            public string status = "";
            public string statusClass = "";
            public string length = "";
            public string cost = "";
            public string corners = "";
            public string explored = "";
            public string milliseconds = "";
            public string snap = "";
            public string reason = "";
            public bool hasHorde;
            public string hordeMode = "";
            public string hordeNote = "";
            public string monsters = "";
            public string chasing = "";
            public string slain = "";
            public string entities = "";
            public string frame = "";
            public string script = "";
            /// <summary>The numbers of the stations, for the touch bar's buttons.</summary>
            public List<string> stationKeys = new List<string>();

            public System.Action toggleHelp;
            public System.Action<int> goTo;
            public System.Action togglePack;
            public System.Action strike;
            public System.Action nextMode;

            /// <summary>data-event-click="ToggleHelp()".</summary>
            public void ToggleHelp() => toggleHelp?.Invoke();

            /// <summary>data-event-click="GoTo(n)": station n, or the plaza for 0.</summary>
            public void GoTo(int station) => goTo?.Invoke(station);

            /// <summary>data-event-click="TogglePack()".</summary>
            public void TogglePack() => togglePack?.Invoke();

            /// <summary>data-event-click="Strike()".</summary>
            public void Strike() => strike?.Invoke();

            /// <summary>data-event-click="NextMode()".</summary>
            public void NextMode() => nextMode?.Invoke();
        }

        [Tooltip("The entity with the HUD's UI Document.")]
        public Entity document;

        [Tooltip("Where 0 puts the hero: the plaza.")]
        public Entity home;

        /// <summary>Whether a panel takes the mouse, so a click there does not walk the hero.</summary>
        public static bool isPointerOverPanel { get; private set; }

        private readonly HudModel hud = new HudModel();
        private UIDataModel model;
        private List<Station> stations = new List<Station>();
        private Station shownStation;
        private int shownSearch;
        private float nextRefresh;

        public override void OnStart()
        {
            stations = Station.All();
            foreach (var station in stations)
            {
                hud.stationKeys.Add(station.order.ToString(CultureInfo.InvariantCulture));
            }
            hud.toggleHelp = () => SetHelp(!hud.helpOpen);
            hud.goTo = GoTo;
            hud.togglePack = () => Pack.current?.Toggle();
            hud.strike = () => Horde.current?.Strike();
            hud.nextMode = () => Horde.current?.NextMode();
            var ui = document ? document.GetComponent<UIDocumentComponent>() : null;
            if (ui == null)
            {
                Log.Error("The HUD needs an entity with a UI Document of app:/data/UI/Hud.rhtml.");
                return;
            }
            model = ui.GetModel("hud");
            model.Bind(hud);
        }

        public override void OnUpdate()
        {
            if (model == null)
            {
                return;
            }
            UpdateKeys();
            if (Time.time < nextRefresh)
            {
                return;
            }
            nextRefresh = Time.time + 0.1f;
            bool changed = hud.touch != Input.touchSupported;
            hud.touch = Input.touchSupported;
            changed |= UpdateStation();
            changed |= UpdatePath();
            changed |= UpdateHorde();
            if (changed)
            {
                model.DirtyAll();
            }
        }

        private void UpdateKeys()
        {
            if (Input.IsPressed(KeyCode.F1))
            {
                SetHelp(!hud.helpOpen);
            }
            if (Input.IsPressed(KeyCode.Digit0))
            {
                GoTo(0);
            }
            for (int i = 0; i < stations.Count && i < 9; ++i)
            {
                if (Input.IsPressed(KeyCode.Digit1 + i))
                {
                    GoTo(i + 1);
                }
            }
        }

        /// <summary>Puts the hero at station <paramref name="number"/> (1 is the first), or on the plaza for 0.</summary>
        private void GoTo(int number)
        {
            var hero = Hero.current;
            if (hero == null)
            {
                return;
            }
            if (number == 0)
            {
                if (home)
                {
                    hero.Warp(home.transform.position);
                    FollowCamera.current?.LookAlong(Vector3.forward);
                }
                return;
            }
            if (number <= stations.Count && stations[number - 1].viewpoint)
            {
                var station = stations[number - 1];
                hero.Warp(station.viewpoint.transform.position);
                FollowCamera.current?.LookAlong(station.transform.rotation * Vector3.forward);
            }
        }

        private void SetHelp(bool open)
        {
            hud.helpOpen = open;
            isPointerOverPanel = open;
            model?.DirtyAll();
        }

        private bool UpdateStation()
        {
            var hero = Hero.current;
            Station nearest = null;
            float best = float.MaxValue;
            if (hero != null)
            {
                Vector3 at = hero.transform.position;
                foreach (var station in stations)
                {
                    Vector3 offset = station.transform.position - at;
                    offset.y = 0.0f;
                    float distance = offset.magnitude;
                    if (distance <= station.radius && distance < best)
                    {
                        best = distance;
                        nearest = station;
                    }
                }
            }
            if (nearest == shownStation)
            {
                return false;
            }
            shownStation = nearest;
            hud.hasStation = nearest != null;
            hud.title = nearest != null ? string.Format("{0}. {1}", nearest.order, nearest.title) : "";
            hud.description = nearest != null ? nearest.description : "";
            hud.tryText = nearest != null ? nearest.tryText : "";
            return true;
        }

        private bool UpdateHorde()
        {
            var horde = Horde.current;
            bool had = hud.hasHorde;
            hud.hasHorde = horde != null;
            if (horde == null)
            {
                return had;
            }
            var culture = CultureInfo.InvariantCulture;
            switch (horde.mode)
            {
                case HordeMode.GroupInstanced:
                    hud.hordeMode = "NavGroup, instanced draws";
                    hud.hordeNote = "A NavGroup a pack walks the monsters; one DrawMeshInstanced call a pack draws them. No entities.";
                    break;
                case HordeMode.GroupEntities:
                    hud.hordeMode = "NavGroup, entities";
                    hud.hordeNote = "A NavGroup a pack walks the monsters; the script moves an entity to each member every frame.";
                    break;
                default:
                    hud.hordeMode = "Nav Agent components";
                    hud.hordeNote = "Each monster is an entity with a Nav Agent component: the engine walks and moves it.";
                    break;
            }
            hud.monsters = string.Format(culture, "{0} of {1}", horde.aliveCount, horde.totalCount);
            hud.chasing = string.Format(culture, "{0} of {1} packs", horde.chasingCount, horde.packCount);
            hud.slain = horde.slainCount.ToString(culture);
            hud.entities = horde.entityCount.ToString(culture);
            hud.frame = horde.frameMilliseconds.ToString("0.00", culture) + " ms";
            hud.script = horde.updateMilliseconds.ToString("0.000", culture) + " ms";
            return true;
        }

        private bool UpdatePath()
        {
            var hero = Hero.current;
            if (hero == null || hero.searches == shownSearch)
            {
                return false;
            }
            shownSearch = hero.searches;
            var path = hero.path;
            var culture = CultureInfo.InvariantCulture;
            hud.hasPath = true;
            hud.status = path.status.ToString();
            hud.statusClass = path.status.ToString().ToLowerInvariant();
            hud.length = path.length.ToString("0.0", culture) + " m";
            hud.cost = path.cost.ToString("0.0", culture);
            hud.corners = path.cornerCount.ToString(culture);
            hud.explored = path.polygonsExplored.ToString(culture);
            hud.milliseconds = hero.searchMilliseconds.ToString("0.000", culture) + " ms";
            hud.snap = hero.snapDistance < 0.0f
                ? "No mesh within 8 m of the click."
                : string.Format(culture, "The click was {0:0.00} m from the mesh, on {1} ground.", hero.snapDistance,
                                hero.clickedArea);
            hud.reason = path.reason;
            return true;
        }
    }
}
