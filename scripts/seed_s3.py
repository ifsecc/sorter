import boto3, os
s3 = boto3.client("s3")
bucket = os.environ["SEED_S3_BUCKET"]
s3.upload_file("data/sample_sales.csv", bucket, "raw/sample_sales.csv")
print("Uploaded.")
