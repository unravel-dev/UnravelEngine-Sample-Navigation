using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A camera that looks down on the hero from above and behind, as in an action role-playing game. The mouse wheel
    /// moves it nearer or further; Q and E turn it around the hero.
    /// </summary>
    public class FollowCamera : ScriptComponent
    {
        [Tooltip("The entity the camera follows.")]
        public Entity target;

        [Tooltip("Degrees the camera looks down.")]
        public float pitch = 52.0f;

        [Tooltip("Degrees around the hero the camera looks from; 0 looks north.")]
        public float yaw = 0.0f;

        [Tooltip("Meters from the hero.")]
        public float distance = 22.0f;

        public float minDistance = 10.0f;
        public float maxDistance = 48.0f;

        [Tooltip("How quickly the camera catches up with the hero; higher follows more tightly.")]
        public float sharpness = 8.0f;

        /// <summary>The camera that follows the hero, while one does.</summary>
        public static FollowCamera current { get; private set; }

        private Vector3 focus;
        private float shownYaw;

        /// <summary>Turns the camera, the short way round, to look along <paramref name="direction"/>.</summary>
        public void LookAlong(Vector3 direction)
        {
            if (direction.x * direction.x + direction.z * direction.z < 0.0001f)
            {
                return;
            }
            float wanted = Mathf.Atan2(direction.x, direction.z) * Mathf.Rad2Deg;
            yaw = wanted + Mathf.Round((yaw - wanted) / 360.0f) * 360.0f;
        }

        public override void OnStart()
        {
            current = this;
            focus = target ? target.transform.position : Vector3.zero;
            shownYaw = yaw;
            Place(1.0f);
        }

        public override void OnUpdate()
        {
            distance = Mathf.Clamp(distance - Input.GetAxis("Mouse ScrollWheel") * 2.0f, minDistance, maxDistance);
            if (Input.IsPressed(KeyCode.Q))
            {
                yaw -= 45.0f;
            }
            if (Input.IsPressed(KeyCode.E))
            {
                yaw += 45.0f;
            }
            float blend = 1.0f - Mathf.Exp(-sharpness * Time.deltaTime);
            if (target)
            {
                focus = Vector3.Lerp(focus, target.transform.position, blend);
            }
            shownYaw = Mathf.Lerp(shownYaw, yaw, blend);
            Place(blend);
        }

        private void Place(float blend)
        {
            Quaternion rotation = Quaternion.Euler(pitch, shownYaw, 0.0f);
            transform.position = focus + new Vector3(0.0f, 1.0f, 0.0f) - rotation * Vector3.forward * distance;
            transform.rotation = rotation;
        }
    }
}
