using System.Collections.Generic;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Patches of ground that flare up in turn: each child is a patch with a Fire Nav Area. The patches are saved
    /// switched off, so the baked mesh leaves them out. A patch that burns is switched on, and the polygons under it
    /// take the Fire area at once, without a rebuild: a polygon takes it when the patch covers half of it, or when it
    /// holds a fifth of the patch. Paths and packs that chase the hero go round the fire while it burns.
    /// </summary>
    public class BurningGround : ScriptComponent
    {
        [Tooltip("How many patches burn at once.")]
        public int burning = 2;

        [Tooltip("Seconds a patch burns before the next one flares up.")]
        public float period = 4.0f;

        private readonly List<Entity> patches = new List<Entity>();
        private int first = -1;
        private float nextFlare;

        public override void OnStart()
        {
            foreach (var child in transform.children)
            {
                patches.Add(child);
            }
            // The first patches flare a period after the scene loads, once the hero had time to come in.
            nextFlare = Time.time + period;
        }

        public override void OnUpdate()
        {
            if (patches.Count == 0 || Time.time < nextFlare)
            {
                return;
            }
            nextFlare = Time.time + period;
            first = (first + 1) % patches.Count;
            for (int i = 0; i < patches.Count; ++i)
            {
                int turn = (i - first + patches.Count) % patches.Count;
                patches[i].SetActive(turn < burning);
            }
        }
    }
}
