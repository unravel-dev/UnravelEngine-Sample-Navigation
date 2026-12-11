using System;
using System.Collections.Generic;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Draws a path as a trail of dots on the ground, made of copies of a template entity: what a walker is about to
    /// walk, in a deployed game too, where gizmos are not drawn.
    /// </summary>
    public class PathDots : ScriptComponent
    {
        [Tooltip("The entity each dot is a copy of. It waits under the ground until play copies it.")]
        public Entity template;

        [Tooltip("Meters between two dots.")]
        public float spacing = 0.75f;

        [Tooltip("How high above the path the dots float, in meters.")]
        public float lift = 0.05f;

        private static readonly Vector3 Hidden = new Vector3(0.0f, -100.0f, 0.0f);
        private readonly List<Entity> dots = new List<Entity>();
        private int shown;

        /// <summary>Lays dots along the corners, from <paramref name="from"/> on: the part of the path still to walk.</summary>
        /// <param name="corners">The path's corners.</param>
        /// <param name="next">The first corner not yet reached.</param>
        /// <param name="from">Where the walker is now.</param>
        public void Show(ReadOnlySpan<Vector3> corners, int next, Vector3 from)
        {
            int count = 0;
            Vector3 start = from;
            float carried = 0.0f;
            for (int i = Math.Max(next, 0); i < corners.Length && count < 400; ++i)
            {
                Vector3 end = corners[i];
                Vector3 step = end - start;
                float length = step.magnitude;
                float at = spacing - carried;
                while (at <= length && count < 400)
                {
                    Place(count++, start + step * (at / Math.Max(length, 0.0001f)));
                    at += spacing;
                }
                carried = length - (at - spacing);
                start = end;
            }
            for (int i = count; i < shown; ++i)
            {
                dots[i].transform.position = Hidden;
            }
            shown = count;
        }

        /// <summary>Hides every dot.</summary>
        public void Hide()
        {
            for (int i = 0; i < shown; ++i)
            {
                dots[i].transform.position = Hidden;
            }
            shown = 0;
        }

        private void Place(int index, Vector3 position)
        {
            while (dots.Count <= index)
            {
                dots.Add(Scene.CloneEntity(template));
            }
            dots[index].transform.position = position + new Vector3(0.0f, lift, 0.0f);
        }
    }
}
