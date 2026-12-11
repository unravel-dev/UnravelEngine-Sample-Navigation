using System.Collections.Generic;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A lamp in the middle of each tile of the Wilds, lit while the tile under it has a mesh. The Wilds' volume bakes in
    /// game, and the hero's Nav Build Around keeps the tiles near it built: lamps light up ahead of the hero and go out
    /// behind it as the tiles past the Drop Radius are dropped.
    /// </summary>
    public class TileLamps : ScriptComponent
    {
        [Tooltip("The look of a lamp whose tile is built.")]
        public Material lit;

        [Tooltip("The look of a lamp whose tile is not.")]
        public Material unlit;

        [Tooltip("A Text that counts the tiles built.")]
        public Entity label;

        [Tooltip("Seconds between two looks at the tiles.")]
        public float interval = 0.25f;

        private readonly List<ModelComponent> lamps = new List<ModelComponent>();
        private readonly List<int> shown = new List<int>();
        private TextComponent text;
        private float nextCheck;
        private int shownCount = -1;

        public override void OnStart()
        {
            text = label ? label.GetComponent<TextComponent>() : null;
            foreach (var child in transform.children)
            {
                var model = child.GetComponent<ModelComponent>();
                if (model != null)
                {
                    lamps.Add(model);
                    shown.Add(-1);
                }
            }
        }

        public override void OnUpdate()
        {
            if (Time.time < nextCheck)
            {
                return;
            }
            nextCheck = Time.time + interval;
            int built = 0;
            for (int i = 0; i < lamps.Count; ++i)
            {
                // A lamp stands off the mesh: the ground at its foot is what the tile holds.
                Vector3 foot = lamps[i].transform.position;
                foot.y = 0.0f;
                int state = Navigation.SamplePosition(foot, 1.0f).HasValue ? 1 : 0;
                built += state;
                if (state != shown[i])
                {
                    lamps[i].SetSharedMaterial(state == 1 ? lit : unlit);
                    shown[i] = state;
                }
            }
            if (text != null && built != shownCount)
            {
                text.text = string.Format("{0} of the Wilds' {1} tiles are built around the hero.", built, lamps.Count);
                shownCount = built;
            }
        }
    }
}
