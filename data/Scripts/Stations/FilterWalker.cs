using System;
using System.Globalization;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Walks back and forth between two posts with a filter of its own: an agent type, areas it keeps off and costs
    /// that replace the project's. Walkers with different filters take different ways between the same posts. With
    /// a repath interval it searches again as it walks, so it turns aside when a Nav Area moves into its way.
    /// </summary>
    public class FilterWalker : ScriptComponent
    {
        [Tooltip("One end of the walk.")]
        public Entity pointA;

        [Tooltip("The other end of the walk.")]
        public Entity pointB;

        [Tooltip("The agent type whose mesh it walks; empty walks the project's first.")]
        public string agentType = "";

        [Tooltip("Areas it never walks, by name, separated by commas, such as \"Water, Mud\".")]
        public string keepOff = "";

        [Tooltip("Costs in place of the project's, such as \"Road=0.3, Water=1\".")]
        public string costs = "";

        [Tooltip("Meters per second.")]
        public float speed = 3.5f;

        [Tooltip("Seconds between two searches while it walks; 0 searches once per walk.")]
        public float repathInterval = 0.0f;

        [Tooltip("Seconds it waits at each post.")]
        public float pause = 0.8f;

        [Tooltip("The Path Dots that show its path.")]
        public Entity pathDots;

        [Tooltip("A Text above it that says what its path cost.")]
        public Entity label;

        private readonly PathWalker walker = new PathWalker();
        private NavFilter filter;
        private PathDots dots;
        private TextComponent text;
        private bool towardB = true;
        private float waitUntil;
        private float nextSearch;

        public override void OnStart()
        {
            filter = MakeFilter();
            dots = pathDots ? pathDots.GetComponent<PathDots>() : null;
            text = label ? label.GetComponent<TextComponent>() : null;
            walker.speed = speed;
            var start = Navigation.SamplePosition(transform.position, 4.0f, filter);
            if (start.HasValue)
            {
                transform.position = start.Value.position;
            }
            waitUntil = Time.time + pause;
        }

        public override void OnUpdate()
        {
            if (filter == null)
            {
                return;
            }
            if (!walker.isWalking)
            {
                if (Time.time < waitUntil)
                {
                    return;
                }
                Search();
                return;
            }
            if (repathInterval > 0.0f && Time.time >= nextSearch)
            {
                Search();
            }
            if (walker.Step(owner, Time.deltaTime))
            {
                towardB = !towardB;
                waitUntil = Time.time + pause;
                dots?.Hide();
                return;
            }
            dots?.Show(walker.path.corners, walker.next, transform.position);
        }

        private void Search()
        {
            Entity goal = towardB ? pointB : pointA;
            if (!goal)
            {
                return;
            }
            nextSearch = Time.time + repathInterval;
            Navigation.FindPath(transform.position, goal.transform.position, walker.path, filter);
            walker.Begin();
            if (text != null)
            {
                var path = walker.path;
                text.text = path.isComplete
                    ? string.Format(CultureInfo.InvariantCulture, "{0}\n{1:0.0} m, cost {2:0.0}", owner.name, path.length, path.cost)
                    : string.Format(CultureInfo.InvariantCulture, "{0}\n{1}", owner.name, path.reason);
            }
        }

        private NavFilter MakeFilter()
        {
            try
            {
                var made = string.IsNullOrWhiteSpace(agentType) ? new NavFilter() : new NavFilter(agentType.Trim());
                var names = keepOff.Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);
                for (int i = 0; i < names.Length; ++i)
                {
                    names[i] = names[i].Trim();
                }
                made.excludedAreas = NavAreas.Mask(names);
                foreach (string entry in costs.Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries))
                {
                    string[] pair = entry.Split('=');
                    if (pair.Length == 2 && float.TryParse(pair[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out float cost))
                    {
                        made.SetCost(pair[0].Trim(), cost);
                    }
                }
                return made;
            }
            catch (ArgumentException error)
            {
                Log.Error(string.Format("{0} has a filter the project does not know: {1}", owner.name, error.Message));
                return null;
            }
        }
    }
}
