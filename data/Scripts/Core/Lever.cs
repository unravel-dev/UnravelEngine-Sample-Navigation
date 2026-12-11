using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A lever the hero pulls by clicking it: it slides a door into a gateway, or back out of it, and turns a Nav Link
    /// off, or on again. The door is a Nav Obstacle. While it slides, agents steer round it; once it has stood still in
    /// the gateway for its Still Time, the tiles under it are built again without the gateway, and every search goes
    /// round. Slid back out, the tiles are built again with the gateway open. A link turned off changes no tile: its
    /// way is closed in place, and agents whose paths cross it search again.
    /// </summary>
    public class Lever : ScriptComponent
    {
        [Tooltip("The door: an entity with a Nav Obstacle, beside the gateway while it is open.")]
        public Entity door;

        [Tooltip("A Nav Link the lever turns off while it is pulled, and on again.")]
        public Entity link;

        [Tooltip("The handle that tips over when the lever is pulled.")]
        public Entity handle;

        [Tooltip("Where the door goes from its open place to shut the gateway, in meters in its parent's space.")]
        public Vector3 slide = new Vector3(3.0f, 0.0f, 0.0f);

        [Tooltip("How long the door takes to slide, in seconds.")]
        public float slideTime = 0.8f;

        /// <summary>Whether the lever is pulled: the gate closed, or closing, and the link off.</summary>
        public bool isClosed { get; private set; }

        private Vector3 openPosition;
        private float progress;

        /// <summary>The lever on an entity or its nearest ancestor, or null.</summary>
        public static Lever Find(Entity target)
        {
            for (Entity current = target; current; current = current.transform.parent)
            {
                var lever = current.GetComponent<Lever>();
                if (lever != null)
                {
                    return lever;
                }
            }
            return null;
        }

        public override void OnStart()
        {
            if (door)
            {
                openPosition = door.transform.localPosition;
            }
        }

        /// <summary>Closes the gate when it is open, and opens it when it is closed.</summary>
        public void Pull()
        {
            isClosed = !isClosed;
            var way = link ? link.GetComponent<NavLinkComponent>() : null;
            if (way != null)
            {
                way.enabled = !isClosed;
            }
            if (handle)
            {
                handle.transform.localRotation = Quaternion.Euler(isClosed ? -35.0f : 35.0f, 0.0f, 0.0f);
            }
        }

        public override void OnUpdate()
        {
            if (!door)
            {
                return;
            }
            float target = isClosed ? 1.0f : 0.0f;
            if (progress == target)
            {
                return;
            }
            float step = Time.deltaTime / Mathf.Max(slideTime, 0.01f);
            progress = isClosed ? Mathf.Min(progress + step, 1.0f) : Mathf.Max(progress - step, 0.0f);
            door.transform.localPosition = openPosition + slide * progress;
        }
    }
}
