import sys

try:
    import cv2
    import numpy as np

except (ImportError, OSError) as error:
    print(
        "DEPENDENCY_ERROR: A required Python package is missing or could not be loaded: "
        + str(error)
        + ". Install the required packages using: py -3 -m pip install opencv-python numpy",
        flush=True
    )

    sys.exit(1)


def read_image(image_path, grayscale):
    """
    Reads an image, including paths containing Unicode characters.
    Returns the image in grayscale or colour, depending on the setting
    """

    try:
        image_data = np.fromfile(
            image_path,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            image_data,
            cv2.IMREAD_GRAYSCALE if grayscale else cv2.IMREAD_COLOR
        )

        if image is None:
            raise ValueError("OpenCV could not decode the image.")

        return image

    except Exception as error:
        raise ValueError(
            f"Could not read image: {error}"
        ) from error


def match_images(screenshot_path, template_path, threshold, grayscale):

    # 1. Read both images using the selected colour mode.

    screenshot = read_image(screenshot_path, grayscale)
    template = read_image(template_path, grayscale)

    if screenshot is None:
        raise ValueError("Could not read screenshot.")

    if template is None:
        raise ValueError("Could not read template image.")

    # 2. Check image dimensions.

    screenshot_height, screenshot_width = screenshot.shape[:2]
    template_height, template_width = template.shape[:2]

    if (template_width > screenshot_width or
            template_height > screenshot_height):
        return False

    # 3. Perform template matching.

    result = cv2.matchTemplate(
        screenshot,
        template,
        cv2.TM_CCOEFF_NORMED
    )

    # 4. Find the best matching location.

    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    # 5. Compare against the matching threshold.

    return max_val >= threshold


def main():

    print("READY", flush=True)
    print("Python matcher ready.", file=sys.stderr, flush=True)

    # Keep waiting for requests from C#.

    while True:

        # Read the screenshot path.

        screenshot_path = sys.stdin.readline()

        if not screenshot_path:
            break

        screenshot_path = screenshot_path.rstrip("\r\n")

        # Read the template path.

        template_path = sys.stdin.readline()

        if not template_path:
            break

        template_path = template_path.rstrip("\r\n")

        # Read the threshold.

        threshold_input = sys.stdin.readline()

        if not threshold_input:
            break

        threshold_input = threshold_input.rstrip("\r\n")


        # Read the grayscale setting.

        grayscale_input = sys.stdin.readline()

        if not grayscale_input:
            break

        grayscale_input = grayscale_input.rstrip("\r\n")

        try:
            threshold = float(threshold_input)

            if not 0.0 <= threshold <= 1.0:
                raise ValueError("Threshold must be between 0.0 and 1.0.")

            if grayscale_input.lower() not in ("true", "false"):
                raise ValueError("Grayscale must be True or False.")

            grayscale = grayscale_input.lower() == "true"

            found = match_images(
                screenshot_path,
                template_path,
                threshold,
                grayscale
            )

            if found:
                print("true", flush=True)
            else:
                print("false", flush=True)

        except Exception as error:
            print(
                f"ERROR|Matching error: {error}",
                flush=True
            )


if __name__ == "__main__":
    main()