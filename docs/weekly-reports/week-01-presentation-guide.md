# Trình bày tuần 1 và tự ôn vấn đáp

Tổng thời gian tuần 1 do sinh viên xác nhận là 10 giờ. Báo cáo trên website sử dụng Markdown kèm liên kết tới thư mục evidence/week-01.

## Kịch bản thực hành khoảng 6 phút

|Thời lượng|Mở màn hình|Lời trình bày gợi ý|
|---|---|---|
|0–1 phút|AWS Academy → Learner Lab, sau đó Console Home|Đây là phiên voclabs của môn học. Khi kiểm tra, Lab hiển thị đã dùng 0 trong 50 USD. Console chọn N. Virginia. Số liệu có thể cập nhật trễ.|
|1–2 phút|IAM → Roles → LabRole → Permissions. VPC → Your VPCs|Role có sẵn có 7 chính sách. Access Analyzer từ chối liệt kê tác vụ tạo policy. VPC mặc định có CIDR 172.31.0.0/16. Lambda dự kiến chỉ gọi dịch vụ quản lý qua HTTPS.|
|2–3 phút|S3 → General purpose buckets → bucket → Objects, Properties|Trước thao tác có 0 bucket general purpose. Sau tạo có 1. Chỉ vào Region, thời gian tạo, Versioning tắt, SSE-S3 và ba tag. Gói demo dự kiến được tạo ở tuần 3.|
|3–4 phút|S3 → Permissions|Block all public access đang bật. Bucket owner enforced vô hiệu ACL. Gói demo sẽ tải qua phiên được phép. Không hiển thị credentials.|
|4–5 phút|Mở architecture.png, sample-feature-flags.json|Giải thích cách SDK kiểm tra bộ nhớ đệm và gọi API khi chưa có kết quả hợp lệ. Nêu trường hợp tester01, nhóm control và tỷ lệ 30%. Chỉ S3 đã được tạo mới.|
|5–6 phút|Mở [duykhang-0243/feature-flag-service](https://github.com/duykhang-0243/feature-flag-service), tài liệu OpenAPI, PROGRESS|Phân biệt kiểm tra cấu trúc tệp với thử API thật. Tuần 2 mới tạo bảng, hai hàm Lambda và các tuyến. Trình bày vai trò chủ trì của sinh viên và các thao tác đã ủy quyền cho ChatGPT Codex. Chỉ nêu kết quả tự kiểm tra có ghi nhận trong nhật ký.|

## Lệnh đối chiếu tùy quyền

Dùng trong phiên CLI đã có sẵn của Lab. Chỉ tiếp tục khi STS hiển thị đúng tài khoản lớp. Các lệnh dưới đây chưa chạy trong phiên soạn báo cáo.

```bash
date -u
aws sts get-caller-identity --query Account --output text
aws configure get region
aws iam get-role --role-name LabRole --query Role.Arn
aws ec2 describe-vpcs --region us-east-1 --query 'Vpcs[].[VpcId,IsDefault,State,CidrBlock]'
B="feature-flag-artifacts-$(aws sts get-caller-identity --query Account --output text)-us-east-1"
aws s3api get-bucket-location --bucket "$B" --region us-east-1
aws s3api get-public-access-block --bucket "$B" --region us-east-1
aws s3api get-bucket-encryption --bucket "$B" --region us-east-1
aws s3api get-bucket-tagging --bucket "$B" --region us-east-1
aws s3api get-bucket-versioning --bucket "$B" --region us-east-1
date -u
```

date ghi thời gian UTC. STS chỉ in Account. configure get region đọc cấu hình profile, có thể trống, nên các truy vấn vùng đều chỉ định us-east-1. IAM và EC2 lần lượt đối chiếu ARN và mạng. S3 kiểm tra lần lượt vị trí, bốn cờ chặn, thuật toán, tag và versioning. Với us-east-1, LocationConstraint có thể null. Bucket chưa từng bật Versioning có thể trả rỗng. Khi AccessDenied, lưu thao tác, thời điểm và mã lỗi, dùng bằng chứng Console được phép. Không tự nâng quyền.

## Tự kiểm tra trước buổi vấn đáp

1. **Tại sao cần SDK?** Để ứng dụng dùng cùng giao diện gọi, TTL và xử lý lỗi. Quyết định nằm tại server.
2. **Tại sao 30% có thể ra 28%?** Đây là tỷ lệ nhóm băm, mẫu người dùng hữu hạn phân bố không đều.
3. **Vì sao tăng rollout không làm mất nhóm cũ?** Dữ liệu băm bất biến, ngưỡng tăng bao phủ các bucket đã chọn.
4. **Nếu người dùng thuộc control và vip?** Quy tắc khớp đầu tiên thắng. Trong mẫu, control đứng trước vip. Ngoại lệ cá nhân còn ưu tiên hơn.
5. **Khi nào tắt chưa có hiệu lực?** Cache còn hạn. SDK đánh giá lại sau TTL vào lần đọc tiếp theo. API nghiệp vụ luôn tự kiểm quyền.
6. **Nếu hai quản trị viên ghi cùng lúc?** Version và điều kiện ghi chặn bản cũ. Client đọc lại sau 412.
7. **Vì sao dùng DynamoDB?** Tải chính là đọc một khóa. Scan danh sách chỉ phù hợp danh mục nhỏ.
8. **SSE-S3 khác Block Public Access thế nào?** Một cơ chế mã hóa dữ liệu lưu trữ, cơ chế kia ngăn cấu hình truy cập công khai.
9. **Đã kiểm tra đầy đủ quyền Lambda chưa?** Chưa. Xem được role không chứng minh quyền PassRole hoặc invoke. Kiểm tra trong tuần 2.
10. **Chi phí 0 USD có được bảo đảm không?** Đây chỉ là số hiển thị tại thời điểm xem. Cần theo dõi tag, lượt gọi, lưu trữ và log.

Tài liệu này phục vụ tự ôn. Trong buổi xác minh cá nhân, tuân thủ quy tắc giảng viên về tài liệu được phép, tự trả lời từ thao tác và bằng chứng gốc.
