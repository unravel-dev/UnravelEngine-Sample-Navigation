using System.Collections.Generic;
using System.Globalization;
using System.Threading.Tasks;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A market crowd whose paths are all asked for with Navigation.FindPathAsync: each villager asks, waits for the
    /// answer without holding up the frame, walks, and asks again. The engine answers waiting requests together at
    /// its commit point, several on worker threads at once. The label counts the answers each second.
    /// </summary>
    public class AsyncMarket : ScriptComponent
    {
        [Tooltip("The villager copied for the crowd. It waits under the ground until play copies it.")]
        public Entity villager;

        [Tooltip("How many villagers walk the market.")]
        public int count = 24;

        [Tooltip("Meters around the market's centre the villagers go to.")]
        public float radius = 8.5f;

        [Tooltip("Meters per second.")]
        public float speed = 2.2f;

        [Tooltip("A Text that counts the answers.")]
        public Entity label;

        private readonly List<Entity> crowd = new List<Entity>();
        private TextComponent text;
        private int answers;
        private int waiting;
        private float countedSince;

        public override void OnStart()
        {
            text = label ? label.GetComponent<TextComponent>() : null;
            countedSince = Time.time;
            if (!villager)
            {
                return;
            }
            for (int i = 0; i < count; ++i)
            {
                var start = Navigation.RandomPoint(transform.position, radius);
                if (!start.HasValue)
                {
                    continue;
                }
                var copy = Scene.CloneEntity(villager);
                copy.transform.position = start.Value;
                crowd.Add(copy);
                _ = Walk(copy);
            }
        }

        public override void OnUpdate()
        {
            float elapsed = Time.time - countedSince;
            if (elapsed < 1.0f || text == null)
            {
                return;
            }
            text.text = string.Format(CultureInfo.InvariantCulture,
                                      "Market: {0} villagers, {1:0} paths answered a second, {2} waiting.",
                                      crowd.Count, answers / elapsed, waiting);
            answers = 0;
            countedSince = Time.time;
        }

        /// <summary>One villager's life: ask for a path, wait for it, walk it, rest and ask again until play ends.</summary>
        private async Task Walk(Entity walker)
        {
            var steps = new PathWalker { speed = speed * Random.Range(0.8f, 1.2f) };
            var token = Application.exitCancellationToken;
            try
            {
                await Wander(walker, steps, token);
            }
            catch (System.OperationCanceledException)
            {
                // Play ended: the crowd goes with it.
            }
        }

        private async Task Wander(Entity walker, PathWalker steps, System.Threading.CancellationToken token)
        {
            while (!token.IsCancellationRequested && Scene.IsEntityValid(walker))
            {
                var target = Navigation.RandomPoint(transform.position, radius);
                if (!target.HasValue)
                {
                    await Awaitable.NextFrameAsync(token);
                    continue;
                }
                ++waiting;
                NavPath path = await Navigation.FindPathAsync(walker.transform.position, target.Value, token);
                --waiting;
                ++answers;
                steps.Begin(path);
                while (steps.isWalking && Scene.IsEntityValid(walker))
                {
                    steps.Step(walker, Time.deltaTime);
                    await Awaitable.NextFrameAsync(token);
                }
                await Awaitable.WaitForSecondsAsync(Random.Range(0.3f, 1.5f), token);
            }
        }
    }
}
