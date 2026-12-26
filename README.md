# retag_lab.py: kiểm thử máy chấm với file `.lab` bị đổi MSV

Script tạo **bản sao** của một file nộp bài Labtainers (`.lab`) với MSV khác. Mục đích là kiểm tra xem máy chấm (CyberLabX / Labtainers grader) có phát hiện được file bị chỉnh sửa định danh hay không.

Đây là công cụ kiểm thử nội bộ dành cho người vận hành và trợ giảng của hệ thống. Không dùng để nộp bài hộ hay mạo danh sinh viên.

## Cách dùng

Yêu cầu: Python 3, chỉ dùng thư viện chuẩn.

```bash
python -I retag_lab.py <file_goc.lab> <MSV_moi> <thu_muc_dau_ra>
```

Ví dụ:

```bash
python -I tools/retag_lab.py "Test bài/B23DCAT904.net-dns-server.lab" B23DCAT999 "Test tamper"
# -> Test tamper/B23DCAT999.net-dns-server.lab
```

- File gốc **không bị sửa**. Script luôn ghi ra file mới trong `<thu_muc_dau_ra>`.
- Tên file gốc phải đúng định dạng `<MSV>.<tên-lab>.lab`, vì script tách MSV cũ từ tên file.

## Script thay đổi những gì

| Thành phần | Xử lý |
|---|---|
| Tên file `.lab` | Đổi MSV |
| Tên zip con `<MSV>.<lab>=<container>.student.zip` | Đổi MSV |
| `.local/.email` trong mỗi zip con | Đổi MSV |
| Chuỗi đầu file `Foil click-happy students` | Giữ nguyên |
| `.local/.seed`, `.local/.watermark` | **Giữ nguyên (có chủ đích)** |
| `docs.zip`, `.bash_history`, `.local/result/*`, file khác | Giữ nguyên nội dung |

Seed và watermark được giữ nguyên để mô phỏng đúng cách một sinh viên gian lận thường làm. Máy chấm có kiểm tra toàn vẹn sẽ thấy seed không khớp với MSV mới.

## Đọc kết quả kiểm thử

| Kết quả khi nộp | Ý nghĩa |
|---|---|
| Bị từ chối hoặc gắn cờ (seed/watermark không khớp) | Máy chấm có kiểm tra toàn vẹn |
| Được chấm bình thường, điểm ghi cho MSV mới | Máy chấm chỉ tin vào `.email` hoặc tên file, đây là **lỗ hổng** |
| Nộp bằng tài khoản khác MSV trong file mà vẫn được chấp nhận | Hệ thống không đối chiếu người nộp với nội dung file |

## Hạn chế

- **Chỉ kiểm thử một kịch bản**: đổi định danh "ngây thơ". Script không mô phỏng trường hợp kẻ gian biết `LAB_MASTER_SEED` và tính lại được seed/watermark hợp lệ. Vượt qua bài test này **không** chứng minh hệ thống an toàn. Vẫn cần đảm bảo master seed là chuỗi ngẫu nhiên, bí mật, và không nằm trong source phát cho sinh viên.
- **Không tham số hoá lại**: nếu lab có tham số hoá theo seed (IP, chuỗi, cổng…), output trong `.local/result/` vẫn là của MSV cũ. Máy chấm kiểm tra giá trị tham số có thể đánh trượt vì lý do này thay vì vì phát hiện gian lận, nên cần xem log để biết chính xác lý do.
- **Chỉ thay MSV ở `.local/.email` và tên file/zip.** Nếu MSV xuất hiện ở chỗ khác (trong output lệnh, file sinh viên tạo, `docs.zip`) thì vẫn còn giá trị cũ. Ở bộ file đã kiểm tra, MSV chỉ nằm trong `.email`.
- **Metadata zip có thể khác bản gốc**: thứ tự entry, mức nén và kích thước file thay đổi khi đóng gói lại. Máy chấm so hash hoặc kích thước file sẽ phát hiện được, nhưng đó không phải dấu hiệu nó có kiểm tra định danh.
- **Giả định định dạng Labtainers chuẩn**: tên file `<MSV>.<lab>.lab`, zip con có đuôi `.student.zip`. Định dạng khác có thể làm script lỗi hoặc bỏ sót.
- MSV mới phải là chuỗi an toàn cho tên file. Script không kiểm tra đầu vào.

## Đạo đức và phạm vi sử dụng

- **Chỉ dùng trên hệ thống bạn có quyền kiểm thử**, ví dụ môi trường test của CyberLabX do bạn hoặc nhóm vận hành, với sự đồng ý của người phụ trách.
- **Không nộp file đã sửa vào lớp học hoặc kỳ chấm thật.** Dùng tài khoản test hoặc MSV giả (ví dụ `B23DCAT999`), không dùng MSV của sinh viên thật.
- **Không dùng để gian lận**: nộp bài hộ, mạo danh hoặc lấy bài của người khác làm bài của mình là vi phạm quy chế học thuật, và có thể vi phạm pháp luật về truy cập trái phép hệ thống.
- **Bảo vệ dữ liệu sinh viên**: file `.lab` chứa lịch sử lệnh và bài làm của sinh viên. Chỉ dùng bản sao cần thiết, không chia sẻ ra ngoài, và xoá các file test sau khi xong.
- **Báo cáo lỗ hổng có trách nhiệm**: nếu máy chấm không phát hiện được, hãy báo cho người phụ trách hệ thống kèm đề xuất khắc phục. Không công bố chi tiết khai thác trước khi lỗ hổng được sửa.
- Giữ công cụ này trong phạm vi nhóm vận hành, không phát cho sinh viên.

## Đề xuất khắc phục nếu kiểm thử thất bại

1. Máy chấm phải tính lại seed từ `LAB_MASTER_SEED` và MSV, rồi so với `.seed` và `.watermark` trong file.
2. Đối chiếu MSV trong file với tài khoản đã đăng nhập để nộp bài.
3. Đổi `LAB_MASTER_SEED` thành chuỗi ngẫu nhiên dài, riêng cho từng lab và từng kỳ, không commit vào source phát cho sinh viên.
4. Tăng tham số hoá trong `parameter.config` để output của mỗi sinh viên là duy nhất.
