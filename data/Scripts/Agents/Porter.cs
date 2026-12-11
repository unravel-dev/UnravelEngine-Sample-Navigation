using System.Threading;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A Nav Agent that carries loads back and forth between two posts with MoveToAsync, waiting a moment at each. Two
    /// porters that start on opposite sides of a narrow door meet in it: each keeps right and they pass.
    /// </summary>
    public class Porter : ScriptComponent
    {
        [Tooltip("The post it starts toward.")]
        public Entity pointA;

        [Tooltip("The post on the other side.")]
        public Entity pointB;

        [Tooltip("Seconds it waits at each post.")]
        public float pause = 0.6f;

        [Tooltip("The label that shows how its last walk ended.")]
        public Entity label;

        private NavAgentComponent agent;
        private TextComponent text;
        private int trips;
        private string tripText = "";

        public override void OnUpdate()
        {
            if (text == null || agent == null)
            {
                return;
            }
            // While it crosses a Nav Link the label names the link's traversal.
            string shown = agent.isOnLink ? string.Format("{0}: {1}", owner.name, agent.linkTraversal) : tripText;
            if (text.text != shown)
            {
                text.text = shown;
            }
        }

        public override void OnStart()
        {
            agent = owner.GetComponent<NavAgentComponent>();
            text = label ? label.GetComponent<TextComponent>() : null;
            tripText = text != null ? text.text : "";
            if (agent == null || !pointA || !pointB)
            {
                Log.Error("A porter needs a Nav Agent and two posts.");
                return;
            }
            _ = Carry(Application.exitCancellationToken);
        }

        private async System.Threading.Tasks.Task Carry(CancellationToken token)
        {
            bool toA = true;
            while (!token.IsCancellationRequested)
            {
                Entity post = toA ? pointA : pointB;
                NavMoveResult result = await agent.MoveToAsync(post.transform.position, token);
                ++trips;
                tripText = string.Format("{0}: trip {1}, {2}", owner.name, trips, result);
                await Awaitable.WaitForSecondsAsync(pause, token);
                toA = !toA;
            }
        }
    }
}
