from django.core.exceptions import ValidationError

MAX_UPLOAD_SIZE = 2 * 1024 * 1024  # 2 MB


def validate_image_size(image):
    if image.size > MAX_UPLOAD_SIZE:
        raise ValidationError("Image must be 2 MB or smaller.")
