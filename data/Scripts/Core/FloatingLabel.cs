using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// Keeps a label over an entity and turned to the camera, so it reads the same from any side.
    /// </summary>
    public class FloatingLabel : ScriptComponent
    {
        [Tooltip("The entity the label floats over; empty keeps it where it is.")]
        public Entity target;

        [Tooltip("Meters above the target.")]
        public float height = 2.4f;

        [Tooltip("The camera the label faces; empty faces the Follow Camera, for labels of a scene loaded beside the playground.")]
        public Entity viewCamera;

        public override void OnLateUpdate()
        {
            if (target)
            {
                transform.position = target.transform.position + new Vector3(0.0f, height, 0.0f);
            }
            if (viewCamera)
            {
                transform.rotation = viewCamera.transform.rotation;
            }
            else if (FollowCamera.current != null)
            {
                transform.rotation = FollowCamera.current.transform.rotation;
            }
        }
    }
}
