using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A sign the hero walks from when it is clicked: to an entity found by name, which may be in another scene. The
    /// Far Field's signs send the hero along the lanes, a path of most of a kilometer that the search finds over the
    /// tiles' graphs.
    /// </summary>
    public class Signpost : ScriptComponent
    {
        [Tooltip("The name of the entity the hero walks to.")]
        public string targetName = "";

        /// <summary>The signpost on an entity or its nearest ancestor, or null.</summary>
        public static Signpost Find(Entity target)
        {
            for (Entity current = target; current; current = current.transform.parent)
            {
                var sign = current.GetComponent<Signpost>();
                if (sign != null)
                {
                    return sign;
                }
            }
            return null;
        }

        /// <summary>Where the sign sends the hero; false when no entity has the name.</summary>
        public bool TryGetDestination(out Vector3 destination)
        {
            Entity target = Scene.FindEntityByName(targetName);
            destination = target ? target.transform.position : transform.position;
            return target;
        }
    }
}
