using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Wanders around a home point: Navigation.RandomPoint picks a point of the mesh within a radius, on ground it can
    /// walk to, and the wanderer walks there, waits, and picks again.
    /// </summary>
    public class Wanderer : ScriptComponent
    {
        [Tooltip("The point it wanders around; empty wanders around where it starts.")]
        public Entity home;

        [Tooltip("Meters around home it picks points within.")]
        public float radius = 7.0f;

        [Tooltip("Meters per second.")]
        public float speed = 2.5f;

        [Tooltip("Seconds it waits at each point.")]
        public float pause = 1.2f;

        [Tooltip("The Path Dots that show its path.")]
        public Entity pathDots;

        private readonly PathWalker walker = new PathWalker();
        private PathDots dots;
        private Vector3 center;
        private float waitUntil;

        public override void OnStart()
        {
            center = home ? home.transform.position : transform.position;
            dots = pathDots ? pathDots.GetComponent<PathDots>() : null;
            walker.speed = speed;
            waitUntil = Time.time + Random.Range(0.0f, pause);
        }

        public override void OnUpdate()
        {
            if (walker.isWalking)
            {
                if (walker.Step(owner, Time.deltaTime))
                {
                    waitUntil = Time.time + pause;
                    dots?.Hide();
                }
                else
                {
                    dots?.Show(walker.path.corners, walker.next, transform.position);
                }
                return;
            }
            if (Time.time < waitUntil)
            {
                return;
            }
            var point = Navigation.RandomPoint(center, radius);
            if (point.HasValue)
            {
                Navigation.FindPath(transform.position, point.Value, walker.path);
                walker.Begin();
            }
            waitUntil = Time.time + pause;
        }
    }
}
