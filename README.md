# retag_lab

> Công cụ kiểm thử máy chấm Labtainers / CyberLabX: tạo bản sao file `.lab` với MSV khác để xem hệ thống có phát hiện được file bị chỉnh sửa định danh hay không.

![Python](https://img.shields.io/badge/python-3.x-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![Scope](https://img.shields.io/badge/scope-internal%20testing-orange)

> [!WARNING]
> Đây là công cụ kiểm thử **nội bộ** dành cho người vận hành và trợ giảng. **Không** dùng để nộp bài hộ, mạo danh sinh viên hay gian lận. Xem mục [Đạo đức và phạm vi sử dụng](#đạo-đức-và-phạm-vi-sử-dụng).

## Mục lục

- [Yêu cầu](#yêu-cầu)
- [Cách dùng](#cách-dùng)
- [Cơ chế hoạt động](#cơ-chế-hoạt-động)
- [Đọc kết quả kiểm thử](#đọc-kết-quả-kiểm-thử)
- [Hạn chế](#hạn-chế)
- [Đạo đức và phạm vi sử dụng](#đạo-đức-và-phạm-vi-sử-dụng)
- [Đề xuất khắc phục](#đề-xuất-khắc-phục)

## Yêu cầu

- Python 3.x
- Không cần cài thêm thư viện (chỉ dùng thư viện chuẩn)

## Cách dùng

```bash
python -I retag_lab.py <file_goc.lab> <MSV_moi> <thu_muc_dau_ra>
```

| Tham số | Mô tả |
|---|---|
| `file_goc.lab` | File nộp bài gốc, tên phải có dạng `<MSV>.<tên-lab>.lab` |
| `MSV_moi` | MSV muốn gán vào bản sao (nên là MSV giả hoặc tài khoản test) |
| `thu_muc_dau_ra` | Thư mục chứa file mới, tự tạo nếu chưa có |

**Ví dụ:**

```bash
python -I tools/retag_lab.py "Test bài/B23DCAT345.net-dns-server.lab" B23DCAT999 "Test tamper"
```

Kết quả:

```text
Test tamper/B23DCAT999.net-dns-server.lab
```

> [!NOTE]
> File gốc **không bị sửa**. Script luôn ghi ra file mới trong thư mục đầu ra.

## Cơ chế hoạt động

File `.lab` là một file ZIP có chuỗi `Foil click-happy students` ở đầu. Bên trong có một zip con cho mỗi container và `docs.zip`:

```text
<MSV>.<lab>.lab
├── <MSV>.<lab>=<container>.student.zip
│   └── .local/
│       ├── .email        ← MSV
│       ├── .seed
│       ├── .watermark
│       └── result/
└── docs.zip
```

Script thay đổi những phần sau:

| Thành phần | Xử lý |
|---|---|
| Tên file `.lab` | ✏️ Đổi MSV |
| Tên zip con `<MSV>.<lab>=<container>.student.zip` | ✏️ Đổi MSV |
| `.local/.email` trong mỗi zip con | ✏️ Đổi MSV |
| Chuỗi đầu file `Foil click-happy students` | Giữ nguyên |
| `.local/.seed`, `.local/.watermark` | 🔒 **Giữ nguyên (có chủ đích)** |
| `docs.zip`, `.bash_history`, `.local/result/*`, file khác | Giữ nguyên |

Seed và watermark được giữ nguyên để mô phỏng đúng cách một sinh viên gian lận thường làm. Máy chấm có kiểm tra toàn vẹn sẽ thấy seed không khớp với MSV mới.

## Đọc kết quả kiểm thử

| Kết quả khi nộp | Ý nghĩa |
|---|---|
| ✅ Bị từ chối hoặc gắn cờ (seed/watermark không khớp) | Máy chấm có kiểm tra toàn vẹn |
| ❌ Được chấm bình thường, điểm ghi cho MSV mới | Máy chấm chỉ tin vào `.email` hoặc tên file, đây là **lỗ hổng** |
| ❌ Nộp bằng tài khoản khác MSV trong file mà vẫn được chấp nhận | Hệ thống không đối chiếu người nộp với nội dung file |

## Hạn chế

> [!IMPORTANT]
> Vượt qua bài test này **không** chứng minh hệ thống an toàn.

- **Chỉ kiểm thử một kịch bản**: đổi định danh "ngây thơ". Script không mô phỏng trường hợp kẻ gian biết `LAB_MASTER_SEED` và tính lại được seed/watermark hợp lệ. Vẫn cần đảm bảo master seed là chuỗi ngẫu nhiên, bí mật, và không nằm trong source phát cho sinh viên.
- **Không tham số hoá lại**: nếu lab có tham số hoá theo seed (IP, chuỗi, cổng…), output trong `.local/result/` vẫn là của MSV cũ. Máy chấm có thể đánh trượt vì sai tham số chứ không phải vì phát hiện gian lận, nên cần xem log để biết chính xác lý do.
- **Phạm vi thay thế hẹp**: chỉ thay MSV ở `.local/.email` và tên file/zip. Nếu MSV xuất hiện ở chỗ khác (trong output lệnh, file sinh viên tạo, `docs.zip`) thì vẫn còn giá trị cũ.
- **Metadata zip khác bản gốc**: thứ tự entry, mức nén và kích thước thay đổi khi đóng gói lại. Máy chấm so hash hoặc kích thước sẽ phát hiện được, nhưng đó không phải dấu hiệu nó có kiểm tra định danh.
- **Giả định định dạng Labtainers chuẩn**: tên file `<MSV>.<lab>.lab`, zip con có đuôi `.student.zip`. Định dạng khác có thể làm script lỗi hoặc bỏ sót.
- **Không kiểm tra đầu vào**: MSV mới phải là chuỗi an toàn cho tên file.

## Đạo đức và phạm vi sử dụng

> [!CAUTION]
> Nộp bài hộ, mạo danh hoặc lấy bài của người khác làm bài của mình là vi phạm quy chế học thuật, và có thể vi phạm pháp luật về truy cập trái phép hệ thống.

- **Chỉ dùng trên hệ thống bạn có quyền kiểm thử**, ví dụ môi trường test của CyberLabX, với sự đồng ý của người phụ trách.
- **Không nộp file đã sửa vào lớp học hoặc kỳ chấm thật.** Dùng tài khoản test hoặc MSV giả (ví dụ `B23DCAT999`), không dùng MSV của sinh viên thật.
- **Bảo vệ dữ liệu sinh viên**: file `.lab` chứa lịch sử lệnh và bài làm của sinh viên. Chỉ dùng bản sao cần thiết, không chia sẻ ra ngoài, và xoá file test sau khi xong.
- **Báo cáo lỗ hổng có trách nhiệm**: nếu máy chấm không phát hiện được, hãy báo cho người phụ trách hệ thống kèm đề xuất khắc phục. Không công bố chi tiết khai thác trước khi lỗ hổng được sửa.
- **Giữ công cụ trong phạm vi nhóm vận hành**, không phát cho sinh viên.

## Đề xuất khắc phục

Nếu kiểm thử cho thấy máy chấm không phát hiện được:

1. Máy chấm phải tính lại seed từ `LAB_MASTER_SEED` và MSV, rồi so với `.seed` và `.watermark` trong file.
2. Đối chiếu MSV trong file với tài khoản đã đăng nhập để nộp bài.
3. Đổi `LAB_MASTER_SEED` thành chuỗi ngẫu nhiên dài, riêng cho từng lab và từng kỳ, không commit vào source phát cho sinh viên.
4. Tăng tham số hoá trong `parameter.config` để output của mỗi sinh viên là duy nhất.

> Credit by Re3on
