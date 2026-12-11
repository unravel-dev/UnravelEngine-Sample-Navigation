using System.Collections.Generic;
using System.Globalization;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A pack of followers in one NavGroup: the crowd walks them, and copies of a template show where they are. P sends
    /// the pack after the hero, where it gathers round it, and P again sends it back to its camp. A group member is no
    /// entity of its own: GetPositions reads the whole pack in one call.
    /// </summary>
    public class Pack : ScriptComponent
    {
        [Tooltip("The model each member is drawn with; it waits under the ground until play copies it.")]
        public Entity template;

        [Tooltip("How many members the pack has.")]
        public int count = 60;

        [Tooltip("How far from the camp the members wait, in meters.")]
        public float campRadius = 5.0f;

        [Tooltip("Meters per second.")]
        public float speed = 5.0f;

        [Tooltip("The label that says what the pack does.")]
        public Entity label;

        /// <summary>Whether the pack follows the hero.</summary>
        public bool isFollowing { get; private set; }

        /// <summary>The pack of the scene, for the HUD's touch bar; null without one.</summary>
        public static Pack current { get; private set; }

        private readonly List<Entity> bodies = new List<Entity>();
        private readonly List<int> members = new List<int>();
        private Vector3[] positions = new Vector3[0];
        private Vector3[] velocities = new Vector3[0];
        private NavGroup group;
        private TextComponent text;
        private float nextLabel;

        public override void OnStart()
        {
            current = this;
            text = label ? label.GetComponent<TextComponent>() : null;
            if (!template)
            {
                Log.Error("The pack needs a template to draw its members with.");
                return;
            }
            group = new NavGroup(count) { speed = speed, radius = 0.35f };
            for (int i = 0; i < count; ++i)
            {
                var start = Navigation.RandomPoint(transform.position, campRadius);
                if (!start.HasValue)
                {
                    continue;
                }
                members.Add(group.Add(start.Value));
                var body = Scene.CloneEntity(template);
                body.transform.position = start.Value;
                bodies.Add(body);
            }
            positions = new Vector3[group.capacity];
            velocities = new Vector3[group.capacity];
        }

        public override void OnUpdate()
        {
            if (group == null)
            {
                return;
            }
            if (Input.IsPressed(KeyCode.P))
            {
                Toggle();
            }
            int read = group.GetPositions(positions);
            group.GetVelocities(velocities);
            for (int i = 0; i < bodies.Count && i < read; ++i)
            {
                bodies[i].transform.position = positions[i];
                Vector3 heading = velocities[i];
                heading.y = 0.0f;
                if (heading.magnitude > 0.2f)
                {
                    bodies[i].transform.rotation = Quaternion.LookRotation(heading);
                }
            }
            UpdateLabel();
        }

        public override void OnDestroy()
        {
            if (current == this)
            {
                current = null;
            }
            group?.Dispose();
            group = null;
        }

        /// <summary>Sends the pack after the hero, or back to its camp.</summary>
        public void Toggle()
        {
            isFollowing = !isFollowing;
            if (isFollowing && Hero.current != null)
            {
                group.Follow(Hero.current.owner, 1.5f);
                return;
            }
            isFollowing = false;
            foreach (int member in members)
            {
                var home = Navigation.RandomPoint(transform.position, campRadius);
                group.SetDestination(member, home.HasValue ? home.Value : transform.position);
            }
        }

        private void UpdateLabel()
        {
            if (text == null || Time.time < nextLabel)
            {
                return;
            }
            nextLabel = Time.time + 0.25f;
            int arrived = 0;
            foreach (int member in members)
            {
                if (group.GetStatus(member) == NavAgentStatus.Arrived)
                {
                    ++arrived;
                }
            }
            // A touch screen has the Pack button of the HUD's bar where a keyboard has P.
            string key = Input.touchSupported ? "Pack" : "P";
            text.text = string.Format(CultureInfo.InvariantCulture,
                                      isFollowing ? "Pack: {0} follow you, {1} have gathered round you. {2} sends them home."
                                                  : "Pack: {0} at the camp, {1} settled. Press {2} and they follow you.",
                                      members.Count, arrived, key);
        }
    }
}
