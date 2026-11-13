# BÁO CÁO BÀN GIAO CUỐI — PAKDD27-PTIT

Ngày lập: 13/11/2026
Người thực hiện: Principal Research Engineer / Repository Release Manager

---

## 1. GITHUB

| Mục | Giá trị |
|---|---|
| URL repository | https://github.com/nicholas-atptit/PAKDD27-PTIT.git |
| Nhánh | `main` |
| Commit SHA | `0e18e761b34dea50d90b0e43f06d723f850f64e5` |
| Số file đã commit | **455** |
| Số commit | 16 |
| Kích thước repository | **31 MB** (thư mục làm việc sau clone) |
| Git LFS | **Không dùng** — file lớn nhất 2,96 MB (`data/metadata/HUMAN_INFORMED_EVENT_REGISTRY.csv`), không có file nào > 50 MB |
| Chế độ hiển thị | **PRIVATE** (đã chuyển từ public **trước khi** upload) |

Đã kiểm tra trạng thái remote trước khi push: repository rỗng (`isEmpty: true`), nên không có
lịch sử cũ để bảo toàn, không cần nhánh review hay pull request, và không force-push.

### Mức độ đầy đủ của code/dữ liệu

**Đầy đủ trong giới hạn quyền phân phối lại.** Toàn bộ mã nghiên cứu được giữ nguyên văn tại
đúng đường dẫn tương đối của bản release đóng dấu: `scripts/` (32 module, gồm cả gói `vdq/`),
`config/` (11 tệp cấu hình lịch sử), `tests/` (52 test), `inputs/`, `outputs/`, `figures/`,
`logs/` (38 log thực thi), các bảng CSV gốc ở thư mục gốc, `manuscript/` (nguồn LaTeX, PDF,
thư mục tài liệu tham khảo, lịch sử 4 phiên bản), `audit/`, `evidence/source_manifest/`,
`archival/`, `docs/`, `environments/`.

**Không có trong repository (vì lý do pháp lý, không phải vì kích thước):**

1. Chuỗi giá thị trường có bản quyền — 3 tệp parquet, gồm 297.736 security-day giá của HOSE,
   IDX, SET và Bursa. Điều khoản dữ liệu thị trường của các sở không cho phép phân phối lại.
2. Tài liệu công bố của bên thứ ba — 314 tệp (115 PDF gốc, 115 văn bản trích xuất, 19 ảnh
   trang, 65 trang/bản đính kèm thu thập). Công khai nhưng không được cấp phép sao chép lại.

Cả hai nhóm đều có **SHA-256, URL gốc và hướng dẫn truy xuất** trong `DATA_AVAILABILITY.md`
và `evidence/source_manifest/`. Không có mục nào bị bỏ mà không ghi lại.

---

## 2. GÓI SUPERVISOR

| Mục | Giá trị |
|---|---|
| Thư mục local | `K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\stage_repo\READY_FOR_SUPERVISOR\` |
| Tệp ZIP | `...\READY_FOR_SUPERVISOR\PAKDD2027_final_evidence_package.zip` |
| Kích thước ZIP | **804.410 bytes** (0,80 MB) |
| SHA-256 ZIP | `5083a7470ae035200a913fe72fd7fd4a819e121ec22baf2f874e317294b57da5` |
| Số thành phần trong ZIP | 49 (ZIP không chứa chính nó) |
| Manifest | `SHA256SUMS.txt` — 50 mục, phủ cả tệp ZIP |
| Kiểm chứng | **PASS** — 50/50 hash khớp sau khi clone mới; `testzip()` sạch |

### Danh mục đã bàn giao

Đủ **tất cả** hạng mục được yêu cầu, không có tệp giữ chỗ (placeholder):

`README_FIRST.md`, `PAPER_FINAL.pdf` (12 trang), `final_34_events_audit.xlsx`,
`evidence_summary.md`, `events_requiring_manual_review.md`, `results_summary.md`,
`reproducibility_check.md`, `paper_results_verified.xlsx`, `event_error_propagation.csv`,
`case_study_analysis.md`, `limitations_and_claims.md`, `evidence_manifest.csv`,
`tables_and_figures/` (Table_1–4 `.csv` + caption, Figure_1–2 `.pdf`/`.png` + caption,
`TABLE_RECONCILIATION.md`), `scripts_and_configs/` (README, `reproduction_commands.md`,
`required_configs/` 11 tệp), `SHA256SUMS.txt`, `PAKDD2027_final_evidence_package.zip`.

Ngoài yêu cầu, thư mục còn có 5 báo cáo kiểm toán chuyên sâu: `image_only_verification.md`,
`missing_source_investigation.md`, `controlled_contrast_independent_review.md`,
`final_scientific_issue_register.md`, `manuscript_change_log.md`.

### `README_FIRST.md` đã trả lời đủ 9 điểm bắt buộc

Tiêu đề và mục tiêu nghiên cứu; phạm vi được kiểm toán; **vì sao cohort cuối có 34 bản ghi**;
**2/34 sự kiện được xác nhận nguồn chặt** (SMGR và SCC); **21 sự kiện còn hiệu lực nền
`UNRESOLVED`**; 7 tài liệu nguồn được phục hồi sau đó; cách xử lý chính sách so sánh
(comparability retention); các vấn đề **cần supervisor quyết định**; vị trí từng hạng mục.

---

## 3. KHẢ NĂNG TÁI LẬP

### Môi trường

CPython **3.13.5**; pandas 3.0.1, numpy 2.2.6, scipy 1.16.1, pyarrow 23.0.1, matplotlib
3.10.5, pypdf 6.14.2, Pillow 11.3.0, pypdfium2 5.14.0, requests 2.32.4, beautifulsoup4
4.13.5, openpyxl 3.1.5, pytest 9.0.2, cryptography 46.0.5.
Pin: `environments/requirements-repo.txt`.

> **Thiếu dependency đã phát hiện:** `cryptography` **không có** trong
> `ENVIRONMENT_MANIFEST.json` của bản release, nhưng pipeline không đọc được 2/95 PDF nếu
> thiếu nó (hai tệp mã hoá AES). Đã bổ sung vào requirements và ghi rõ trong
> `REPRODUCIBILITY.md` §1.

### Lệnh đã dùng

```bash
git clone https://github.com/nicholas-atptit/PAKDD27-PTIT.git
cd PAKDD27-PTIT
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r environments/requirements-repo.txt
python -m pytest tests/ -q
```

### Kết quả đo được (trên clone mới)

| Hạng mục | Kết quả |
|---|---|
| Test suite | **45 passed / 5 failed / 2 errors** |
| 7 test không pass | **Tất cả** `FileNotFoundError` trỏ đúng 3 parquet có bản quyền hoặc 1 PDF bên thứ ba. **Không có** lỗi logic hay assertion nào trên dữ liệu hiện có |
| Phase 5 gate | **17/17 mục khớp** (`audit/independent_review/scripts/verify_phase5_gate.py`) |
| Source inventory | **454 dòng, 0 sai hash, 0 thiếu** |
| Supervisor manifest | **50/50 khớp** |
| ZIP lồng | 49 thành phần, `testzip()` sạch |

### Số liệu tái lập chính xác

34 sự kiện / 27 mã / 4 thị trường / **33 episode giá**; trung vị MRL **−16,9953 %**;
trung bình **−16,5791 %**; Q25/Q75 **−25,1504 % / −2,7148 %**; matched **18 cặp / 14 mã**
(trung bình −2,6356 pp); kích thước ablation **56/38/34/34/34/32**;
B0 **57 sự kiện / 33 mã / 107 công bố canonical**; ứng viên cuối **46 sự kiện / 34 mã**.

### Bốn mức độ tái lập — KHÔNG gộp thành một chữ PASS

1. **Tái lập mới hoàn toàn:** 45/52 test chạy từ clone sạch; toàn bộ số liệu tổng hợp và 17/17
   mục Phase 5 tính lại từ tệp trong repo.
2. **Dựa trên log thực thi kế thừa:** 135 test của bản release (52+19+31+33) — chỉ 52 test
   thuộc repo này; **83 test** còn lại đọc từ ba release anh em được pin bằng đường dẫn tuyệt
   đối `K:` trong `config/run_v1.json`, nên **không tái lập được từ clone**.
3. **Kiểm chứng độc lập từ đầu ra cấp sự kiện:** đúng (mục 1 ở trên).
4. **Không tái lập được:** chạy toàn pipeline (`run_e4.py`, `run_finalization.py`,
   `reproduce_check.py`, `run_validation.py`) — cần chuỗi giá có bản quyền và PDF nguồn.

---

## 4. HẠN CHẾ KHOA HỌC CÒN LẠI

### 4.1 Hiệu lực sự kiện nền chưa giải quyết (lịch sử)

**203/359** bản ghi ở trạng thái `underlying_event_validity = UNRESOLVED`. Trong cohort cuối
34 sự kiện, **21** mang trạng thái này. Chỉ **2/34** là `strict_source_confirmed`. Con số 34
**không** phải "34 sự kiện đã được xác nhận nguồn".

### 4.2 Quyết định eligibility cần xem xét

Bảy tài liệu nguồn được phục hồi trong quá trình kiểm toán cho thấy **5 trường hợp nội dung
tài liệu mâu thuẫn với cách phân loại sự kiện trong registry** (ví dụ HA-0055 là *báo cáo kết
quả* chào mua, không phải bản thân giao dịch; HA-0234 là văn bản làm rõ kế hoạch giảm đòn bẩy
ngày 17/12/2025). Đây là **vấn đề thiết kế sự kiện**, không phải thiếu bằng chứng — và cần
tác giả quyết định, không thể tự động sửa mà không thay đổi cohort.

**Đơn vị nghiên cứu chưa được định nghĩa dứt khoát:** 34 bản ghi sự kiện ↔ 33 đường giá;
HA-0190 gộp hai vụ án dân sự trong một bản ghi.

### 4.3 Hạn chế phân phối lại nguồn

Xem mục 1. Hệ quả trực tiếp: **không ai có thể chạy lại toàn pipeline** từ repo này. Mọi
*thống kê* vẫn kiểm chứng được; mọi *phép tính từ giá thô* thì không.

### 4.4 Giới hạn nhận dạng thống kê

- **Recovery@100 và RMST100 là `NOT IDENTIFIED`** trong cohort cuối (thời lượng cuối là
  censoring với Ŝ(60) = 0,0294 > 0). Không có horizon nào đạt quy tắc support.
- **`reference_price` không phải một kênh độc lập:** nó đúng bằng giá đóng cửa phiên trước
  theo cách dựng (kiểm chứng **418/418** event-arm, sai khác tối đa 2,8e-14). Vì vậy mô hình
  ba cơ chế trên thực tế chỉ có **hai** kênh độc lập (root + timing). Đã ghi vào Methods.
- **Hai trong bốn controlled contrast không nhận dạng duy nhất:** SAB và INTP phụ thuộc thứ
  tự phân rã (SAB: 0,29 pp); chỉ MAPI độc lập thứ tự.
- **"Phân rã cộng chính xác" của BTS là một đồng nhất thức đại số** (`CF_EQUALS_B0 = True`,
  nên `other ≡ 0`; 16/17 thành phần biên bị ép bằng 0), không phải một phát hiện thực nghiệm.
- **Độ chính xác phân loại CHƯA ĐƯỢC THIẾT LẬP.** Không tồn tại tập validation do người gán
  nhãn (`human_adjudicator_final_label` trống ở cả 359 dòng). Không được đọc các con số
  failure-mode như precision hay recall.

---

## 5. TÌNH TRẠNG HOÀN THÀNH

| Điều kiện | Trạng thái |
|---|---|
| 1. Repo chứa mã nghiên cứu thực và dữ liệu được phép phân phối | **ĐẠT** |
| 2. Hướng dẫn tái lập dùng được từ clone mới | **ĐẠT** (45/52 test, 17/17 gate) |
| 3. `READY_FOR_SUPERVISOR` đủ hạng mục | **ĐẠT** (không thiếu mục nào) |
| 4. Mọi tệp được version, checksum, nhất quán nội bộ | **ĐẠT** (454 inventory + 50 manifest, 0 lỗi) |
| 5. ZIP supervisor được kiểm chứng | **ĐẠT** |
| 6. Trạng thái remote được kiểm chứng độc lập | **ĐẠT** (`gh api` + `git ls-remote` = `0e18e76`) |

**Sáu điều kiện hoàn thành đều ĐẠT.** Tuy nhiên cần nói rõ: *repository đã hoàn tất*, còn
*luận văn thì chưa được kiểm chứng đầy đủ* — bốn hạn chế ở mục 4 vẫn mở và hai trong số đó
(mục 4.2) cần quyết định của tác giả/supervisor trước khi gửi phản biện độc lập.

---

## 6. CÁC SAI SÓT ĐÃ PHÁT HIỆN VÀ SỬA TRONG QUÁ TRÌNH XUẤT BẢN

Ghi lại để minh bạch, vì ba trong bốn lỗi chỉ lộ ra khi **clone thật**:

1. **CRLF phá huỷ toàn bộ hash.** `.gitattributes` đặt `* text=auto eol=lf` khiến 24/49 mục
   manifest sai sau clone. Đã chuyển thành `* -text`: lưu và checkout đúng từng byte.
2. **Tái cấu trúc thư mục làm hỏng code.** Việc đổi `scripts/` → `src/` khiến test suite không
   thu thập được (`conftest.py`, `common.py` và 11 module dùng đường dẫn anh em cố định).
   Đã khôi phục đúng bố cục gốc: 220/221 tệp mirror trùng byte với bản release, ngoại lệ duy
   nhất được ghi rõ (`scripts/vdq/io.py` cho phép ghi đè `PAKDD27_DATA_ROOT`).
3. **33 log bị loại âm thầm** bởi quy tắc `*.log`, trong khi source inventory vẫn trích dẫn
   chúng → sau clone hiện "MISSING". Đã đưa vào git (48 KB, không có thông tin mật).
4. **Source inventory cũ** trỏ 91/107 đường dẫn vào bố cục `src/` đã bỏ. Đã sinh lại: 454
   dòng, kiểm chứng 454/454.

Ngoài ra đã tự phát hiện và **rút lại hai kết luận sai của chính mình** (mâu thuẫn tỷ lệ sở
hữu CII; số quyết định DHG) thay vì công bố chúng như phát hiện.

---

## 7. VIỆC CẦN SUPERVISOR QUYẾT ĐỊNH

1. **Năm tài liệu phục hồi mâu thuẫn với thiết kế sự kiện** — có sửa phân loại (kéo theo thay
   đổi cohort) hay giữ nguyên và ghi nhận như hạn chế?
2. **Định nghĩa đơn vị nghiên cứu** — 34 sự kiện hay 33 episode giá; HA-0190 gộp hai vụ án.
3. **Có/không gửi phản biện độc lập** khi độ chính xác phân loại chưa được thiết lập và chưa
   có tập validation do người gán nhãn.

---

*Báo cáo này chỉ mô tả trạng thái đã kiểm chứng bằng lệnh thực thi. Mọi con số đều lấy từ
artifact, không lấy từ ghi nhớ hay tóm tắt.*
