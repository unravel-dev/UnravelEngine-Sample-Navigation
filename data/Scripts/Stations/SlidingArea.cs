using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Slides its entity back and forth along its local X axis, such as a patch of burning ground with a Nav Area on
    /// it. The Nav Area moves with it in play: the polygons under it take its area while it is there, with no tile
    /// rebuilt, and walkers that search again turn aside.
    /// </summary>
    public class SlidingArea : ScriptComponent
    {
        [Tooltip("Meters to each side of where it starts.")]
        public float range = 6.0f;

        [Tooltip("Seconds for one trip there and back.")]
        public float period = 12.0f;

        private Vector3 start;

        public override void OnStart()
        {
            start = transform.localPosition;
        }

        public override void OnUpdate()
        {
            float phase = Time.time * 2.0f * Mathf.PI / Mathf.Max(period, 0.1f);
            transform.localPosition = start + new Vector3(Mathf.Sin(phase) * range, 0.0f, 0.0f);
        }
    }
}
