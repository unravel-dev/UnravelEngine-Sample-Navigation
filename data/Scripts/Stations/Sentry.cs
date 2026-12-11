using System.Globalization;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Asks whether it could walk to the hero in a straight line: Navigation.Raycast walks the line over the mesh and
    /// stops at the first edge, such as a wall or a crate. The beam reaches the hero, green, when the walk is clear,
    /// and stops red where the edge is when it is not. A charge or a dash would check its line this way.
    /// </summary>
    public class Sentry : ScriptComponent
    {
        [Tooltip("The beam: a thin box stretched from the sentry to where the line stops.")]
        public Entity beam;

        [Tooltip("The beam's look while the line is clear.")]
        public Material clear;

        [Tooltip("The beam's look while an edge stops it.")]
        public Material blocked;

        [Tooltip("A Text that reads out the raycast.")]
        public Entity label;

        [Tooltip("Meters within which it watches the hero.")]
        public float range = 22.0f;

        private static readonly Vector3 Hidden = new Vector3(0.0f, -100.0f, 0.0f);
        private ModelComponent beamModel;
        private TextComponent text;
        private int shown = -1;

        public override void OnStart()
        {
            beamModel = beam ? beam.GetComponent<ModelComponent>() : null;
            text = label ? label.GetComponent<TextComponent>() : null;
        }

        public override void OnUpdate()
        {
            var hero = Hero.current;
            if (hero == null || !beam)
            {
                return;
            }
            Vector3 from = transform.position;
            Vector3 to = hero.transform.position;
            if (Vector3.Distance(from, to) > range)
            {
                beam.transform.position = Hidden;
                if (text != null)
                {
                    text.text = "Sentry: come closer.";
                }
                return;
            }
            var hit = Navigation.Raycast(from, to);
            Vector3 end = hit.HasValue ? hit.Value.position : to;
            Vector3 lifted = new Vector3(0.0f, 0.5f, 0.0f);
            Vector3 span = end - from;
            span.y = 0.0f;
            float length = Mathf.Max(span.magnitude, 0.01f);
            beam.transform.position = from + lifted + (end - from) * 0.5f;
            beam.transform.rotation = Quaternion.LookRotation(span / length);
            beam.transform.localScale = new Vector3(0.08f, 0.08f, length);
            int state = hit.HasValue ? 0 : 1;
            if (state != shown && beamModel != null)
            {
                beamModel.SetSharedMaterial(hit.HasValue ? blocked : clear);
            }
            shown = state;
            if (text != null)
            {
                text.text = hit.HasValue
                    ? string.Format(CultureInfo.InvariantCulture, "Sentry: an edge stops the walk {0:0.0} m out.", hit.Value.distance)
                    : "Sentry: a straight walk reaches you.";
            }
        }
    }
}
