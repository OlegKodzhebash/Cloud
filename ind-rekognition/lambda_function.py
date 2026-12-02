import boto3
from botocore.exceptions import ClientError

rekognition = boto3.client("rekognition")

LABEL_CONFIDENCE = 80       # порог для тегов, %
MODERATION_CONFIDENCE = 60  # порог для модерации, %


def lambda_handler(event, context):
    image = {"S3Object": {"Bucket": event["bucket"], "Name": event["key"]}}

    try:
        labels = rekognition.detect_labels(
            Image=image, MaxLabels=10, MinConfidence=LABEL_CONFIDENCE
        )
        moderation = rekognition.detect_moderation_labels(
            Image=image, MinConfidence=MODERATION_CONFIDENCE
        )
    except ClientError as e:
        return {
            "verdict": "error",
            "error_code": e.response["Error"]["Code"],
            "message": e.response["Error"]["Message"],
        }

    tags = [
        {"name": l["Name"], "confidence": round(l["Confidence"], 1)}
        for l in labels["Labels"]
    ]
    flagged = [m["Name"] for m in moderation["ModerationLabels"]]

    return {
        "verdict": "rejected" if flagged else "approved",
        "tags": tags,
        "moderation_flags": flagged,
    }
