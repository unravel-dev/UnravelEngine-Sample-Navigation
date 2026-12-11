using System.Globalization;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Runs for the nearest wall when the hero comes close: Navigation.FindNearestEdge finds the closest point of the
    /// mesh's edge within a distance, and it walks there. When the hero leaves, it walks home.
    /// </summary>
    public class CoverSeeker : ScriptComponent
    {
        [Tooltip("Meters from the hero at which it runs for cover.")]
        public float alarmDistance = 7.0f;

        [Tooltip("Meters around it the edge is looked for in.")]
        public float searchDistance = 10.0f;

        [Tooltip("Meters per second.")]
        public float speed = 4.5f;

        [Tooltip("The Path Dots that show its path.")]
        public Entity pathDots;

        [Tooltip("A Text above it that says what it does.")]
        public Entity label;

        private readonly PathWalker walker = new PathWalker();
        private PathDots dots;
        private TextComponent text;
        private Vector3 home;
        private bool hiding;

        public override void OnStart()
        {
            home = transform.position;
            dots = pathDots ? pathDots.GetComponent<PathDots>() : null;
            text = label ? label.GetComponent<TextComponent>() : null;
            walker.speed = speed;
        }

        public override void OnUpdate()
        {
            var hero = Hero.current;
            if (hero != null)
            {
                bool near = Vector3.Distance(hero.transform.position, home) < alarmDistance;
                if (near && !hiding)
                {
                    Hide();
                }
                else if (!near && hiding)
                {
                    hiding = false;
                    Navigation.FindPath(transform.position, home, walker.path);
                    walker.Begin();
                    SetText("Scout: going home.");
                }
            }
            if (walker.Step(owner, Time.deltaTime))
            {
                dots?.Hide();
            }
            else if (walker.isWalking)
            {
                dots?.Show(walker.path.corners, walker.next, transform.position);
            }
        }

        private void Hide()
        {
            hiding = true;
            var edge = Navigation.FindNearestEdge(home, searchDistance);
            if (!edge.HasValue)
            {
                SetText("Scout: no wall within reach.");
                return;
            }
            Navigation.FindPath(transform.position, edge.Value.position, walker.path);
            walker.Begin();
            SetText(string.Format(CultureInfo.InvariantCulture, "Scout: the nearest wall is {0:0.0} m away.", edge.Value.distance));
        }

        private void SetText(string value)
        {
            if (text != null)
            {
                text.text = value;
            }
        }
    }
}
