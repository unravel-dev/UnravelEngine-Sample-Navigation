using System;
using System.Diagnostics;
using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// The hero you play, a Nav Agent of the highest priority: click the ground and it walks there, and the crowd gives
    /// way to it. Holding the button steers it as the pointer moves. A click on a lever walks up to it and pulls it, and
    /// a click on a signpost walks to where it points.
    /// Each click also asks FindPath for the same path, so the HUD shows what a search finds: its status, length, cost,
    /// corners, the polygons it looked at, how long it took, and why a path is partial.
    /// </summary>
    public class Hero : ScriptComponent
    {
        [Tooltip("The camera whose view the clicks land in.")]
        public Entity viewCamera;

        [Tooltip("The Path Dots that show the hero's path.")]
        public Entity pathDots;

        [Tooltip("The ring put where the path ends.")]
        public Entity targetMarker;

        [Tooltip("Seconds between two searches while the button is held.")]
        public float steerInterval = 0.12f;

        [Tooltip("How close the hero walks to a lever before it pulls it, in meters.")]
        public float reach = 1.8f;

        /// <summary>The hero of the scene, for the HUD and the stations.</summary>
        public static Hero current { get; private set; }

        /// <summary>The path the last click's search found.</summary>
        public NavPath path { get; } = new NavPath();

        /// <summary>Milliseconds the last search took, measured around the call.</summary>
        public float searchMilliseconds { get; private set; }

        /// <summary>How far the clicked point was from the mesh, in meters; negative when no mesh is within reach.</summary>
        public float snapDistance { get; private set; } = -1.0f;

        /// <summary>The area of the ground clicked, by name.</summary>
        public string clickedArea { get; private set; } = "";

        /// <summary>How many searches the hero has made.</summary>
        public int searches { get; private set; }

        private static readonly Vector3 Hidden = new Vector3(0.0f, -100.0f, 0.0f);
        private readonly Stopwatch watch = new Stopwatch();
        private readonly Vector3[] corners = new Vector3[16];
        private NavAgentComponent agent;
        private CameraComponent cameraComponent;
        private PathDots dots;
        private Lever pendingLever;
        private float nextSteer;

        public override void OnStart()
        {
            current = this;
            cameraComponent = viewCamera ? viewCamera.GetComponent<CameraComponent>() : null;
            dots = pathDots ? pathDots.GetComponent<PathDots>() : null;
            agent = owner.GetComponent<NavAgentComponent>();
            if (agent == null)
            {
                Log.Error("The hero needs a Nav Agent.");
            }
            HideMarker();
        }

        public override void OnUpdate()
        {
            if (agent == null)
            {
                return;
            }
            UpdateClicks();
            if (IsWalking())
            {
                int count = agent.GetCorners(corners);
                dots?.Show(new ReadOnlySpan<Vector3>(corners, 0, count), 0, transform.position);
            }
            else
            {
                dots?.Hide();
                HideMarker();
            }
            UpdateLever();
        }

        /// <summary>Whether the hero walks toward a destination.</summary>
        public bool IsWalking() => agent != null && agent.hasDestination &&
                                   (agent.status == NavAgentStatus.Moving || agent.status == NavAgentStatus.Waiting);

        /// <summary>Puts the hero on the mesh near <paramref name="position"/>, standing still.</summary>
        public void Warp(Vector3 position)
        {
            var hit = Navigation.SamplePosition(position, 4.0f);
            agent?.Warp(hit.HasValue ? hit.Value.position : position);
            agent?.Stop();
            pendingLever = null;
            dots?.Hide();
            HideMarker();
        }

        /// <summary>Walks to <paramref name="point"/>: its Nav Agent walks there, and a search of the same path fills the HUD.</summary>
        public void WalkTo(Vector3 point)
        {
            var sampled = Navigation.SamplePosition(point, 8.0f);
            snapDistance = sampled.HasValue ? sampled.Value.distance : -1.0f;
            clickedArea = sampled.HasValue ? NavAreas.GetName(sampled.Value.area) : "";
            watch.Restart();
            Navigation.FindPath(transform.position, point, path);
            watch.Stop();
            searchMilliseconds = (float)watch.Elapsed.TotalMilliseconds;
            ++searches;
            agent.SetDestination(point);
            if (path.cornerCount > 0 && targetMarker)
            {
                var found = path.corners;
                targetMarker.transform.position = found[found.Length - 1] + new Vector3(0.0f, 0.03f, 0.0f);
            }
        }

        private void UpdateClicks()
        {
            if (Hud.isPointerOverPanel)
            {
                return;
            }
            bool pressed = Input.IsPressed(MouseButton.Left);
            bool held = Input.IsDown(MouseButton.Left);
            if (!pressed && !(held && Time.time >= nextSteer))
            {
                return;
            }
            nextSteer = Time.time + steerInterval;
            if (cameraComponent == null || !cameraComponent.ScreenPointToRay(Input.mousePosition, out Ray ray))
            {
                return;
            }
            var hit = Physics.Raycast(ray, 500.0f);
            if (!hit.HasValue)
            {
                return;
            }
            var lever = pressed ? Lever.Find(hit.Value.entity) : null;
            pendingLever = lever;
            var sign = pressed && lever == null ? Signpost.Find(hit.Value.entity) : null;
            if (sign != null && sign.TryGetDestination(out Vector3 destination))
            {
                WalkTo(destination);
                return;
            }
            WalkTo(lever != null ? lever.transform.position : hit.Value.point);
        }

        private void UpdateLever()
        {
            if (pendingLever == null)
            {
                return;
            }
            Vector3 offset = pendingLever.transform.position - transform.position;
            offset.y = 0.0f;
            if (offset.magnitude <= reach)
            {
                pendingLever.Pull();
                pendingLever = null;
                agent.Stop();
            }
            else if (!IsWalking())
            {
                pendingLever = null;
            }
        }

        private void HideMarker()
        {
            if (targetMarker)
            {
                targetMarker.transform.position = Hidden;
            }
        }
    }
}
