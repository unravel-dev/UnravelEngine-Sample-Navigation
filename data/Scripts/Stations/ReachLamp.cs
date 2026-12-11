using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A lamp that asks twice a second whether it can be walked to from a post: green when it can, red when it cannot,
    /// with the reason the path search gives. Points on two islands are answered without a search; a gateway that a
    /// Nav Area closes makes a search keep off it.
    /// </summary>
    public class ReachLamp : ScriptComponent
    {
        [Tooltip("Where the walk would start.")]
        public Entity from;

        [Tooltip("The lamp's look while it can be reached.")]
        public Material reachable;

        [Tooltip("The lamp's look while it cannot.")]
        public Material unreachable;

        [Tooltip("A Text that says why it cannot be reached.")]
        public Entity label;

        [Tooltip("What the label calls this lamp.")]
        public string lampName = "Lamp";

        private readonly NavPath path = new NavPath();
        private ModelComponent model;
        private TextComponent text;
        private float nextCheck;
        private int shown = -1;

        public override void OnStart()
        {
            model = owner.GetComponent<ModelComponent>();
            text = label ? label.GetComponent<TextComponent>() : null;
        }

        public override void OnUpdate()
        {
            if (Time.time < nextCheck || !from)
            {
                return;
            }
            nextCheck = Time.time + 0.5f;
            Vector3 start = from.transform.position;
            Vector3 target = transform.position;
            bool isReachable = Navigation.IsReachable(start, target);
            string reason = "";
            if (!isReachable)
            {
                Navigation.FindPath(start, target, path);
                reason = path.reason;
            }
            int state = isReachable ? 1 : 0;
            if (state != shown && model != null)
            {
                model.SetSharedMaterial(isReachable ? reachable : unreachable);
            }
            shown = state;
            if (text != null)
            {
                text.text = isReachable ? lampName + ": reachable." : lampName + ": not reachable.\n" + reason;
            }
        }
    }
}
