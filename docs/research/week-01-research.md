# Nghiên cứu dịch vụ cờ tính năng

Nội dung nghiên cứu làm cơ sở để sinh viên lựa chọn giải pháp. Các ví dụ về quy tắc và bộ nhớ đệm minh họa thiết kế, chưa phải kết quả kiểm thử trên AWS.

## Từ phát hành phần mềm đến quyết định cho từng người

Feature flag hay feature toggle là một điểm lựa chọn có tên trong chương trình. Cả hai giao diện giỏ hàng phải có trong bản build trước khi có thể đổi qua lại. Việc phát hành cho người dùng được tách khỏi thời điểm triển khai bản build. Khi tính năng ổn định, cần gỡ nhánh cũ và cờ để tránh tăng số tổ hợp kiểm thử.

Biến cấu hình thông thường như timeout có một giá trị cho môi trường. Dịch vụ flag đánh giá một cấu hình theo ngữ cảnh từng yêu cầu. A/B testing còn cần giả thuyết, phân nhóm thử nghiệm, đo hành vi và phân tích thống kê. Rollout 30% chỉ là chính sách phân phối. Không thể suy ra giao diện mới tốt hơn từ tỷ lệ này.

## Targeting và tính ổn định

User targeting xử lý ngoại lệ cho một định danh. Group targeting dùng tư cách thành viên đã xác minh. Nếu hai nhóm xung đột, thứ tự trong mảng quy tắc quyết định kết quả. Công tắc tắt toàn cục ưu tiên cao nhất. Xem [luồng đánh giá](../architecture/data-flow.md) để biết cách mã hóa đầu vào SHA-256 và các trường hợp biên.

SDK là thư viện mà ứng dụng gọi để lấy kết quả, giới hạn thời gian chờ và giữ cache. Python phục vụ ứng dụng hoặc công cụ thử nghiệm. JavaScript phục vụ trình duyệt. Hai SDK cùng nhận quyết định từ Lambda, tránh sai khác giữa cách băm của hai runtime. Cache cục bộ giảm số lần gọi và độ trễ nhưng có thể trả kết quả cũ đến hết TTL. TTL 30 giây là thời gian hiệu lực của cache ứng dụng, độc lập với tính năng xóa item hết hạn của DynamoDB. SDK chỉ tải lại khi ứng dụng đọc lần tiếp theo.

## Năm dịch vụ trong kiến trúc

|Dịch vụ|Cách dùng và đánh đổi|
|---|---|
|Lambda [1]|Thực thi hai handler theo yêu cầu. Tách luồng ghi khỏi đọc giúp quan sát lỗi riêng. Lần khởi động lạnh có thể tăng thời gian phản hồi.|
|API Gateway [2]|HTTP API công bố REST qua HTTPS. Xác thực ở biên và chuyển yêu cầu tới Lambda. Cần kiểm tra cấu hình CORS và quyền invoke.|
|DynamoDB [3,9]|GetItem theo flagKey và điều kiện phiên bản phù hợp tải đọc. Mô hình một item hạn chế số ngoại lệ. RDS phù hợp hơn nếu phải JOIN nhiều quan hệ.|
|S3 [4,7,8]|Lưu bản build HTML, CSS và SDK đã đóng gói theo mã commit. Người vận hành tải về bằng phiên Lab được phép và chạy cục bộ. Tránh phụ thuộc máy chủ tĩnh công khai.|
|CloudWatch [5]|Logs giải thích lý do đánh giá, metrics theo dõi độ trễ và lỗi, alarm phát hiện lỗi kéo dài. Cần giới hạn lưu log và tránh chiều metric theo từng user.|

Serverless giảm vận hành máy chủ và cho phép đo theo lượt gọi. Đổi lại, hệ thống chịu quota, thời gian khởi động và phụ thuộc dịch vụ quản lý. Thiết kế một vùng giảm khối lượng thực hành, chấp nhận gián đoạn cấp vùng. Phương án xử lý tại client khi lỗi xem [API](../api-design/api-specification.md).

## Tài liệu AWS đã đối chiếu ngày 11/12/2026

1. [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)
2. [API Gateway Developer Guide](https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html)
3. [DynamoDB  •  Thành phần và khóa](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)
4. [S3  •  Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
5. [CloudWatch User Guide](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)
6. [Lambda và VPC](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html)
7. [Mã hóa S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html)
8. [S3 Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)
9. [DynamoDB  •  Điều kiện khi ghi](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html)
10. [API Gateway  •  IAM](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)
11. [API Gateway  •  JWT](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)
12. [IAM  •  Chẩn đoán AccessDenied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)
13. [IAM Access Analyzer  •  Danh mục quyền](https://docs.aws.amazon.com/service-authorization/latest/reference/list_accessanalyzer.html)
