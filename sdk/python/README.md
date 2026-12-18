# Python SDK · bản đầu

Client Python ký request bằng AWS SigV4 thông qua credential từ `boto3.Session`. Chỉ dùng trong môi trường server/trusted runtime có IAM role hoặc credential phiên AWS; không nhúng credential hoặc SDK này vào frontend trình duyệt.

## Dùng thử

```python
from feature_flags import FeatureFlagClient

client = FeatureFlagClient(
    endpoint="https://<api-id>.execute-api.us-east-1.amazonaws.com",
    region="us-east-1",
)

decision = client.evaluate("new_cart")
print(decision["enabled"], decision["reason"])
```

Cài `boto3` trong môi trường chạy và cấu hình credential bằng IAM role hoặc AWS session theo hướng dẫn của Learner Lab. Không lưu key trong mã nguồn. SDK cache phản hồi thành công tối đa 30 giây; có thể gọi `client.clear_cache("new_cart")` sau khi biết cấu hình đã đổi. API lỗi hoặc phản hồi không hợp lệ trả `enabled=False`, `reason="FALLBACK"`; fallback không được cache.

## Giới hạn hiện tại

Đây là bản đầu, chưa có kết quả kiểm thử tích hợp hoặc minh chứng AWS. Backend hiện dùng hồ sơ thử nghiệm cố định ở phía Lambda, vì vậy API chưa nhận danh tính user/group từ SDK. Cache chỉ phân biệt theo `flagKey` phù hợp với hành vi hiện tại của backend. Không dùng cache này làm cơ chế phân quyền nghiệp vụ.
