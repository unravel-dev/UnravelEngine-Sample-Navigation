using System.Collections.Generic;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// One exhibit of the playground: what the HUD says while the hero is near it, and where the number keys put the
    /// hero.
    /// </summary>
    public class Station : ScriptComponent
    {
        [Tooltip("The station's number: its key puts the hero at its viewpoint.")]
        public int order;

        public string title = "Station";

        [Tooltip("What the station shows, one or two sentences.")]
        public string description = "";

        [Tooltip("What to try here, shown under the description.")]
        public string tryText = "";

        [Tooltip("Where the number key puts the hero.")]
        public Entity viewpoint;

        [Tooltip("The station's text shows while the hero is within this many meters of it.")]
        public float radius = 13.0f;

        /// <summary>Every station of the scene, in order.</summary>
        public static List<Station> All()
        {
            var stations = new List<Station>();
            foreach (var entity in Scene.FindEntitiesWithComponent<Station>())
            {
                stations.Add(entity.GetComponent<Station>());
            }
            stations.Sort((a, b) => a.order.CompareTo(b.order));
            return stations;
        }
    }
}
