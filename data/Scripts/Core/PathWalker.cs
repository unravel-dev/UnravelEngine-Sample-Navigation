using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Walks an entity along a path's corners at a speed, turning it to face the way it goes. The navigation queries
    /// find the path; this only follows the straight lines between its corners and does not steer around other
    /// walkers.
    /// </summary>
    public sealed class PathWalker
    {
        /// <summary>The path being walked. Fill it with Navigation.FindPath, then call <see cref="Begin()"/>.</summary>
        public NavPath path = new NavPath();

        /// <summary>Meters per second.</summary>
        public float speed = 4.0f;

        /// <summary>Degrees per second the walker turns at.</summary>
        public float turnSpeed = 720.0f;

        /// <summary>The first corner not yet reached.</summary>
        public int next { get; private set; }

        /// <summary>Whether corners are left to walk to.</summary>
        public bool isWalking => next < path.cornerCount;

        /// <summary>Starts walking the path from its first corner, which is where the walker stands.</summary>
        public void Begin()
        {
            next = path.cornerCount > 1 ? 1 : path.cornerCount;
        }

        /// <summary>Starts walking another path, such as one FindPathAsync answered.</summary>
        public void Begin(NavPath found)
        {
            path = found;
            Begin();
        }

        /// <summary>Stops where the walker is.</summary>
        public void Stop()
        {
            next = path.cornerCount;
        }

        /// <summary>Moves <paramref name="walker"/> toward the next corners for <paramref name="deltaTime"/> seconds.</summary>
        /// <returns>True on the frame it reaches the last corner.</returns>
        public bool Step(Entity walker, float deltaTime)
        {
            if (!isWalking)
            {
                return false;
            }
            var transform = walker.transform;
            Vector3 position = transform.position;
            float budget = speed * deltaTime;
            var corners = path.corners;
            Vector3 heading = Vector3.zero;
            while (budget > 0.0f && next < corners.Length)
            {
                Vector3 target = corners[next];
                Vector3 toTarget = target - position;
                float distance = toTarget.magnitude;
                if (distance > 0.0001f)
                {
                    heading = toTarget / distance;
                }
                if (distance > budget)
                {
                    position += toTarget * (budget / distance);
                    budget = 0.0f;
                }
                else
                {
                    position = target;
                    budget -= distance;
                    ++next;
                }
            }
            transform.position = position;
            Vector3 flat = new Vector3(heading.x, 0.0f, heading.z);
            if (flat.sqrMagnitude > 0.0001f)
            {
                Quaternion facing = Quaternion.LookRotation(flat.normalized);
                transform.rotation = Quaternion.RotateTowards(transform.rotation, facing, turnSpeed * deltaTime);
            }
            return !isWalking;
        }
    }
}
