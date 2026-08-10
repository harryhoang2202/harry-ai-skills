# Hướng Dẫn Sử Dụng HQ Tech AI Skills Hiệu Quả

Tài liệu này hướng dẫn cách dùng bộ **HQ Tech AI Skills** trong dự án mới và dự án đã có. Mục tiêu không phải là "cài thêm prompt", mà là đưa AI agent vào một quy trình làm việc có kỷ luật: hiểu domain, ghi lại quyết định, chia việc theo lát dọc, viết test qua hành vi, debug bằng feedback loop, và cải thiện kiến trúc có kiểm soát.

## 1. HQ Tech AI Skills Là Gì?

HQ Tech AI Skills là bộ hướng dẫn làm việc cho OpenAI Codex và GitHub Copilot.

Catalog canonical không tự được agent phát hiện. Mỗi công cụ dùng adapter hoặc
instruction file riêng:

| Công cụ | File được tạo |
|---|---|
| OpenAI Codex | `.codex/skills/<skill>/SKILL.md` và `agents/openai.yaml` |
| GitHub Copilot | `.github/skills/<skill>/SKILL.md` |
| Instruction chung cho Copilot | `.github/copilot-instructions.md` |

Ngoài instruction file, bộ skill còn tạo các file hỗ trợ làm việc dài hạn:

| File / thư mục | Vai trò |
|---|---|
| `.ai_docs/CONTEXT.md` | Ghi glossary, domain language, khái niệm quan trọng của project |
| `.ai_docs/adr/` | Lưu Architecture Decision Record, tức các quyết định kiến trúc |
| `.ai_docs/architecture-friction.md` | Ghi lại điểm ma sát kiến trúc phát hiện trong lúc debug hoặc phát triển |
| `.ai_docs/issues/` | Lưu issue draft khi chưa publish được lên issue tracker |
| `.ai_docs/prd/` | Lưu PRD draft khi chưa publish được lên issue tracker |
| `.ai_docs/reports/` | Lưu report HTML/Markdown do skill tạo ra |
| `.ai_docs/handoff/` | Lưu tài liệu handoff giữa các phiên hoặc agent |
| `.ai_docs/out-of-scope/` | Lưu quyết định từ chối feature để triage lần sau không lặp lại |

Các file này rất quan trọng. Skill càng có nhiều ngữ cảnh đúng, AI agent càng ít đoán mò và càng giữ được tính nhất quán của codebase.

## 2. Cách Gọi Skill Khi Làm Việc Với AI

Trong OpenAI Codex, gọi skill bằng `$skill-name`:

```text
$diagnose API tạo order thỉnh thoảng trả 500 khi cart có coupon. Hãy tạo feedback loop trước rồi mới sửa.
```

Trong GitHub Copilot, gọi skill bằng `/skill-name`:

```text
/diagnose API tạo order thỉnh thoảng trả 500 khi cart có coupon. Hãy tạo feedback loop trước rồi mới sửa.
```

Hoặc viết tự nhiên nhưng nêu rõ ý định:

```text
Hãy dùng skill diagnose để debug lỗi API tạo order bị 500 khi cart có coupon.
```

Các ví dụ còn lại trong tài liệu dùng dạng `/skill-name` của GitHub Copilot.
Khi dùng OpenAI Codex, thay dấu `/` đầu tiên bằng `$`.

Cách gọi hiệu quả cần có 4 phần:

1. Skill muốn dùng.
2. Mục tiêu cụ thể.
3. Bối cảnh liên quan.
4. Ràng buộc hoặc tiêu chí hoàn thành.

Ví dụ tốt:

```text
/tdd build luồng user chọn gói subscription, nhập payment method, tạo invoice, và thấy trạng thái active. Ưu tiên test qua public API, không test private method.
```

Ví dụ kém:

```text
Làm subscription.
```

## 3. Nhóm Skill Chính

### 3.1. Engineering Skills

| Skill | Dùng khi nào | Kết quả mong muốn |
|---|---|---|
| `/diagnose` | Bug khó, lỗi không rõ nguyên nhân, performance regression | Có feedback loop, tìm nguyên nhân, sửa lỗi, thêm regression test |
| `/tdd` | Làm feature hoặc bug fix theo test-first | Một lát dọc nhỏ: test đỏ, code xanh, refactor |
| `/zoom-out` | Chưa hiểu một khu vực code | Bản đồ read-only có evidence, scope, caller, interface và luồng dữ liệu |
| `/grill-with-docs` | Muốn đối chiếu plan với domain docs và code | Inspect mặc định; propose/apply glossary và ADR khi được yêu cầu rõ |
| `/improve-codebase-architecture` | Muốn tìm cơ hội refactor, giảm coupling, tăng testability | Báo cáo các điểm ma sát và đề xuất cải thiện kiến trúc |
| `/triage` | Quản lý issue, phân loại bug/enhancement, chuẩn bị issue cho agent | Issue có trạng thái rõ: needs-info, ready-for-agent, ready-for-human |
| `/to-prd` | Biến cuộc trao đổi hiện tại thành PRD | PRD rõ problem, solution, user stories, decisions, testing |
| `/to-issues` | Chia plan hoặc PRD thành issue nhỏ | Danh sách issue theo vertical slice, có dependency và mức HITL/AFK |

### 3.2. Productivity Skills

| Skill | Dùng khi nào | Kết quả mong muốn |
|---|---|---|
| `/grill-me` | Muốn stress-test plan bằng đối thoại từng quyết định | Mỗi lượt một câu hỏi quan trọng, có decision ledger và điểm dừng rõ |
| `/handoff` | Muốn lưu artifact để chuyển session hoặc agent | Handoff kiểm chứng từ branch, HEAD, diff, artifacts và kết quả validation |
| `/caveman` | Muốn nén riêng câu trả lời hiện tại | Câu trả lời ngắn nhưng giữ uncertainty, điều kiện, cấu trúc và safety |
| `/write-a-skill` | Muốn tạo hoặc cập nhật skill trong catalog của repo | Canonical skill, lifecycle, adapters và validation đồng bộ |

## 4. Workflow Cho Project Mới

Project mới nên dùng skill để tạo nền móng đúng ngay từ đầu: domain rõ, quyết định được ghi lại, feature được chia nhỏ, test đi trước code.

### 4.1. Bước 1: Cài skill

Không chỉ copy `.ai_docs/skills/`: đây là canonical source, không phải discovery
location. Cài theo một trong hai cách:

1. Copy `.ai_docs/skills/`, `scripts/sync-codex-skill-stubs.py` và
   `scripts/lint-skills.py`, rồi chạy
   `python3 scripts/sync-codex-skill-stubs.py` để sinh adapter cho các skill
   `stable`.
2. Hoặc copy cả canonical source lẫn adapter đã sinh: `.codex/skills/` cho Codex
   và `.github/skills/` cho GitHub Copilot; copy linter nếu muốn kiểm tra catalog
   trong project đích.

Sau khi cài, chạy `python3 scripts/lint-skills.py`. Chế độ đồng bộ toàn cục không
tự xóa adapter cũ hoặc ngoài manifest; lint sẽ báo các adapter thừa để người duy
trì xử lý có chủ đích.

### 4.2. Bước 2: Viết `.ai_docs/CONTEXT.md`

Ngay từ đầu, điền các phần sau:

```md
# Domain Context

Project này giải quyết vấn đề gì, cho ai, trong bối cảnh nào?

## Language

### Account

...

### Subscription

...

### Invoice

...

## Actors

- Admin
- End user
- Billing operator

## Durable invariants

- Một user chỉ có một active subscription tại một thời điểm.
- Invoice không được sửa sau khi đã paid.
```

Không cần hoàn hảo từ đầu. Cứ cập nhật dần khi domain rõ hơn.

### 4.3. Bước 3: Làm rõ ý tưởng bằng `/grill-me`

Dùng khi bạn mới có ý tưởng hoặc yêu cầu còn mơ hồ.

Prompt mẫu:

```text
/grill-me Tôi muốn xây feature subscription cho SaaS. Hãy hỏi từng câu một để làm rõ actor, luồng chính, edge case, payment states, cancellation, upgrade/downgrade.
```

Kết quả tốt là bạn có câu trả lời rõ cho:

- Ai dùng feature?
- User journey chính là gì?
- State nào tồn tại?
- Edge case nào phải xử lý?
- Điều gì chưa làm ở phase đầu?

Khi session còn hiện diện, câu trả lời trực tiếp cho câu hỏi đang mở hoặc lệnh
`skip`/`defer` sẽ tự tiếp tục workflow; không cần gọi lại skill mỗi lượt. `stop`
hoặc `wrap up` đóng session, nên lần khởi động sau phải gọi skill rõ ràng.

### 4.4. Bước 4: Chốt domain và quyết định bằng `/grill-with-docs`

Dùng khi plan bắt đầu đủ rõ và cần đưa vào tài liệu sống của project.

Prompt mẫu:

```text
/grill-with-docs inspect Dựa trên plan subscription vừa trao đổi, hãy kiểm tra thuật ngữ với .ai_docs/CONTEXT.md, hỏi các điểm còn mơ hồ, và đề xuất ADR nếu có quyết định kiến trúc quan trọng.
```

Mặc định skill chỉ inspect. Sau khi quyết định được xác nhận, gọi
`/grill-with-docs apply` để cập nhật đúng context và tạo ADR khi cần.

Ví dụ ADR nên ghi:

- Chọn Stripe làm payment provider.
- Dùng webhook để đồng bộ trạng thái invoice.
- Tách billing context khỏi user management.
- Dùng event-driven integration giữa Billing và Entitlement thay vì synchronous HTTP.

### 4.5. Bước 5: Tạo PRD bằng `/to-prd`

Dùng khi đã có đủ ngữ cảnh và muốn biến cuộc trao đổi thành tài liệu sản phẩm.

Prompt mẫu:

```text
/to-prd Tạo PRD cho feature subscription từ toàn bộ ngữ cảnh hiện tại. Ưu tiên user stories đầy đủ, implementation decisions rõ, và testing decisions cụ thể.
```

PRD tốt nên có:

- Problem statement.
- Solution.
- User stories.
- Implementation decisions.
- Testing decisions.
- Out of scope.

### 4.6. Bước 6: Chia việc bằng `/to-issues`

Dùng để biến PRD hoặc plan thành các issue nhỏ, độc lập.

Prompt mẫu:

```text
/to-issues Chia PRD subscription thành các issue theo vertical slice. Mỗi issue phải demo được riêng, có test, và đánh dấu AFK hoặc HITL.
```

Ưu tiên vertical slice, không chia theo layer.

Không tốt:

```text
Issue 1: tạo database schema
Issue 2: tạo API
Issue 3: tạo UI
```

Tốt hơn:

```text
Issue 1: User có thể chọn plan và tạo pending subscription
Issue 2: User có thể hoàn tất payment và thấy subscription active
Issue 3: User có thể cancel subscription cuối kỳ
```

### 4.7. Bước 7: Implement bằng `/tdd`

Dùng cho từng issue hoặc từng lát nhỏ.

Prompt mẫu:

```text
/tdd Implement issue "User có thể chọn plan và tạo pending subscription". Hãy bắt đầu bằng một integration test qua public API, sau đó implement lát nhỏ nhất để test pass.
```

Nguyên tắc:

- Một test trước.
- Một phần implementation nhỏ.
- Test pass.
- Refactor nếu cần.
- Lặp lại.

Tránh viết tất cả test trước rồi mới code tất cả. Skill `/tdd` ưu tiên vertical slice, không làm horizontal slice.

### 4.8. Workflow khuyến nghị cho project mới

```text
Cài skill
→ Viết .ai_docs/CONTEXT.md sơ bộ
→ /grill-me
→ /grill-with-docs inspect
→ /grill-with-docs apply sau khi xác nhận thay đổi docs
→ /to-prd
→ /to-issues
→ /tdd cho từng issue
→ /diagnose khi có bug
→ /handoff khi kết thúc phiên dài
```

## 5. Workflow Cho Project Đã Có

Project đã có thường có nhiều luật ngầm, thuật ngữ lẫn lộn, và quyết định kiến trúc chưa được ghi lại. Mục tiêu đầu tiên là giúp AI hiểu codebase trước khi yêu cầu nó sửa lớn.

### 5.1. Bước 1: Cài skill vào repo

copy skills folder vào thư mục .ai_docs/skills trong dự án của bạn

### 5.2. Bước 2: Dùng `/zoom-out` để hiểu khu vực quan trọng

Prompt mẫu:

```text
/zoom-out Tôi chưa hiểu module billing. Hãy đọc code liên quan và cho tôi bản đồ read-only có evidence cho module, public interfaces, callers, data flow, và thuật ngữ domain đang được dùng.
```

Kết quả mong muốn:

- Biết module nào là trung tâm.
- Biết caller chính.
- Biết luồng request/data.
- Biết tên domain đang dùng trong code.
- Biết điểm nào chưa rõ cần hỏi con người.

### 5.3. Bước 3: Bổ sung `.ai_docs/CONTEXT.md`

Sau khi hiểu khu vực code, dùng `/grill-with-docs propose` để duyệt domain facts,
sau đó dùng `apply` để cập nhật `.ai_docs/CONTEXT.md`.

Nên ghi:

- Thuật ngữ domain đang tồn tại trong code.
- Thuật ngữ dễ nhầm.
- Actor.
- Business invariant.
- Mapping giữa tên trong code và tên trong sản phẩm nếu khác nhau.

Ví dụ:

```md
# Billing

Billing sở hữu nghĩa vụ thanh toán và trạng thái subscription liên quan.

## Language

### Plan

Gói giá user có thể chọn trước khi tạo Subscription.

- **Legacy aliases:** `Package`

### Subscription

Quan hệ đang hoạt động hoặc chờ thanh toán giữa Account và Plan.

### Entitlement

Quyền sử dụng tính năng được suy ra từ Subscription.

## Durable invariants

- `cancelled` nghĩa là không renew ở cuối kỳ, không phải mất quyền ngay lập tức.
```

### 5.4. Bước 4: Ghi lại ADR cho quyết định đã có

Với project cũ, không cần viết ADR cho mọi thứ. Chỉ ghi quyết định ảnh hưởng dài hạn.

Ví dụ:

```text
/grill-with-docs inspect Hãy đọc billing module và giúp tôi xác định các quyết định kiến trúc đã tồn tại nhưng chưa có ADR. Hỏi tôi từng quyết định nếu cần xác nhận.
```

ADR nên trả lời:

- Quyết định là gì?
- Vì sao chọn như vậy?
- Có phương án nào bị loại?
- Hệ quả là gì?
- Khi nào nên xem lại quyết định?

### 5.5. Bước 5: Debug bằng `/diagnose`

Khi có bug, tránh yêu cầu AI sửa ngay. Hãy yêu cầu nó tạo feedback loop trước.

Prompt mẫu:

```text
/diagnose Bug: API apply coupon đôi khi trả tổng tiền sai khi user có subscription đang trial. Hãy tạo feedback loop tái hiện lỗi, xác nhận failure mode, rồi mới sửa và thêm regression test.
```

Workflow đúng:

```text
Reproduce
→ Minimise
→ Hypothesise
→ Instrument
→ Fix
→ Regression test
```

Sau khi fix, nếu phát hiện kiến trúc gây khó debug, ghi vào `.ai_docs/architecture-friction.md`.

Ví dụ:

```md
## From Diagnose: Coupon total wrong during trial subscription

- Symptom: Tổng tiền sai khi trial subscription có coupon.
- Friction: Logic pricing nằm rải ở API handler, coupon service, subscription service.
- Candidate: Gom pricing rules sau một public interface testable.
```

### 5.6. Bước 6: Cải thiện kiến trúc bằng `/improve-codebase-architecture`

Dùng khi đã có đủ hiểu biết, không nên dùng ngay lúc vừa mở repo.

Prompt mẫu:

```text
/improve-codebase-architecture Hãy phân tích billing và pricing. Dựa trên .ai_docs/CONTEXT.md, ADR, và .ai_docs/architecture-friction.md, tìm các module shallow, coupling cao, khó test, rồi đề xuất cải thiện theo mức độ ưu tiên.
```

Kết quả tốt:

- Không chỉ nói "refactor".
- Chỉ ra file/module liên quan.
- Nêu vấn đề cụ thể.
- Đề xuất interface mới hoặc module sâu hơn.
- Giải thích lợi ích về locality, leverage, testability.
- Có mức độ ưu tiên.

### 5.7. Bước 7: Biến cải thiện thành issue nhỏ

Sau khi có đề xuất kiến trúc, dùng `/to-issues`.

Prompt mẫu:

```text
/to-issues Chia đề xuất cải thiện pricing architecture thành các issue nhỏ. Mỗi issue phải giữ behavior hiện tại, có regression test, và merge được độc lập.
```

Nguyên tắc với project cũ:

- Không gom refactor lớn một lần.
- Mỗi issue giữ behavior cũ.
- Mỗi issue có test bảo vệ.
- Ưu tiên tạo interface trước, di chuyển caller dần.

### 5.8. Workflow khuyến nghị cho project đã có

```text
Cài skill
→ /zoom-out khu vực cần làm
→ /grill-with-docs inspect
→ /grill-with-docs apply để cập nhật CONTEXT/ADR đã xác nhận
→ /diagnose bug hiện tại
→ Ghi architecture friction
→ /improve-codebase-architecture
→ /to-issues
→ /tdd từng lát nhỏ
→ /handoff khi đổi phiên hoặc đổi agent
```

## 6. Cách Viết Prompt Hiệu Quả

### 6.1. Công thức prompt

```text
/<skill> [mục tiêu cụ thể].
Bối cảnh: [module, bug, feature, issue, file liên quan].
Ràng buộc: [không phá API, giữ behavior cũ, ưu tiên integration test, không refactor ngoài scope].
Hoàn thành khi: [test pass, có PRD, có issue breakdown, có report].
```

### 6.2. Ví dụ prompt cho bug

```text
/diagnose Checkout đôi khi tạo 2 invoice cho cùng một payment intent.
Bối cảnh: lỗi xuất hiện khi webhook Stripe retry.
Ràng buộc: không đổi public API, không tắt idempotency hiện tại.
Hoàn thành khi: có test tái hiện retry webhook và fix pass test.
```

### 6.3. Ví dụ prompt cho feature

```text
/tdd Build feature user đổi plan subscription từ Basic sang Pro.
Bối cảnh: billing module đã có create subscription và cancel subscription.
Ràng buộc: test qua public API, không mock internal pricing logic.
Hoàn thành khi: user đổi plan thành công, invoice được tạo, entitlement cập nhật.
```

### 6.4. Ví dụ prompt cho kiến trúc

```text
/improve-codebase-architecture Phân tích module notification.
Bối cảnh: hiện email, webhook, in-app notification đang gọi lẫn nhau.
Ràng buộc: ưu tiên cải thiện testability và giảm coupling, không đề xuất rewrite toàn bộ.
Hoàn thành khi: có 3 đến 5 candidate cụ thể, mỗi candidate có benefit và migration plan nhỏ.
```

### 6.5. Ví dụ prompt cho handoff

```text
/handoff Phiên sau sẽ tiếp tục implement issue subscription cancellation. Hãy tạo artifact chuyển giao, kiểm chứng branch, HEAD, diff, file liên quan và kết quả test hiện tại trước khi ghi.
```

## 7. Cách Duy Trì Tài Liệu Sống

### 7.1. `.ai_docs/CONTEXT.md`

Cập nhật khi:

- Có thuật ngữ domain mới.
- Phát hiện thuật ngữ bị dùng lẫn lộn.
- Chốt business rule quan trọng.
- Thêm actor hoặc workflow chính.

Không nên ghi:

- Chi tiết implementation dễ thay đổi từng ngày.
- Todo nhỏ.
- Log debug.

### 7.2. `.ai_docs/adr/`

Tạo ADR khi:

- Chọn database, queue, provider, framework.
- Chọn module boundary quan trọng.
- Chọn consistency model.
- Chọn cách xử lý event/webhook/job.
- Quyết định có trade-off rõ ràng.

Không cần ADR cho:

- Rename nhỏ.
- Bug fix nhỏ.
- Style code thông thường.

### 7.3. `.ai_docs/architecture-friction.md`

Cập nhật khi:

- Debug khó vì logic phân tán.
- Test khó viết vì interface không rõ.
- Một thay đổi nhỏ phải sửa nhiều nơi.
- Module chỉ pass-through, không có leverage.
- Có coupling khiến AI hoặc developer khó hiểu code.

File này là nguồn đầu vào tốt cho `/improve-codebase-architecture`.

### 7.4. Duy trì bộ skill

Bộ skill dùng `.ai_docs/skills` làm nguồn chính. Với các skill `stable` trong
manifest, `.codex/skills` và `.github/skills` chứa adapter/stub để Codex và
Copilot phát hiện skill. Chế độ đồng bộ toàn cục không tự xóa adapter legacy,
demoted hoặc project-specific; linter báo mọi adapter ngoài danh sách `stable`
để tránh skill cũ tiếp tục được phát hiện ngoài ý muốn.

Khi sửa hoặc thêm skill:

```text
Sửa .ai_docs/skills/<group>/<skill>/SKILL.md
→ Chạy scripts/sync-codex-skill-stubs.py --check --name <skill>
→ Với skill stable, chạy scripts/sync-codex-skill-stubs.py --name <skill>
→ Chạy lại chế độ --check theo tên
→ Chạy scripts/lint-skills.py
```

`scripts/sync-codex-skill-stubs.py` đồng bộ frontmatter/stub sang `.codex/skills`
và `.github/skills`, đồng thời đồng bộ `agents/openai.yaml` sang `.codex/skills`.
Skill experimental không có adapter. Khi một skill bị demote hoặc deprecated,
chỉ lệnh có `--name <skill>` mới dọn adapter generated của đúng skill đó; script
từ chối nếu pointer không khớp hoặc thư mục chứa file ngoài cấu trúc generated.

`scripts/lint-skills.py` kiểm:

- Canonical frontmatter chỉ có đúng một `name`, một `description` dạng string,
  và trigger `Use when`; quoted/underscore/duplicate/unexpected keys bị từ chối.
- Mỗi lifecycle entry trong manifest có cả `name`, `path` và trỏ đúng canonical skill.
- Skill stable trong manifest khớp với skill đã installed.
- Toàn bộ nội dung stub stable trong `.codex/skills` khớp output generator.
- Toàn bộ nội dung stub stable trong `.github/skills` khớp output generator và
  không có adapter ngoài danh sách `stable`.
- `agents/openai.yaml` tồn tại và có prompt mặc định.
- Link markdown nội bộ không bị gãy.
- Không còn đường dẫn tài liệu sống cũ ngoài chuẩn `.ai_docs`.

## 8. Anti-Patterns Cần Tránh

### 8.1. Gọi AI sửa ngay khi chưa có feedback loop

Không tốt:

```text
Sửa bug checkout.
```

Tốt hơn:

```text
/diagnose Sửa bug checkout bị double invoice. Tạo test hoặc script tái hiện trước, rồi mới sửa.
```

### 8.2. Chia issue theo layer

Không tốt:

```text
Issue 1: database
Issue 2: backend
Issue 3: frontend
```

Tốt hơn:

```text
Issue 1: User tạo pending subscription end-to-end
Issue 2: User hoàn tất payment end-to-end
Issue 3: User cancel subscription end-to-end
```

### 8.3. Refactor lớn không có test bảo vệ

Không tốt:

```text
Refactor toàn bộ billing cho sạch.
```

Tốt hơn:

```text
/tdd Tạo regression test cho behavior pricing hiện tại, sau đó extract pricing calculator sau một public interface nhỏ.
```

### 8.4. Để `.ai_docs/CONTEXT.md` trống

Nếu `.ai_docs/CONTEXT.md` trống, AI sẽ phải tự suy đoán từ code. Với project lớn, điều này dễ dẫn đến sai thuật ngữ, sai assumption, và refactor lệch domain.

### 8.5. Dùng quá nhiều skill cùng lúc

Không nên:

```text
/grill-me /to-prd /to-issues /tdd làm hết subscription.
```

Nên đi theo từng bước:

```text
/grill-me làm rõ subscription.
```

Sau khi rõ:

```text
/to-prd tạo PRD từ ngữ cảnh vừa chốt.
```

Sau khi PRD ổn:

```text
/to-issues chia PRD thành vertical slices.
```

## 9. Checklist Áp Dụng Cho Team

### 9.1. Checklist khởi tạo project mới

- [ ] Cài skill vào repo.
- [ ] Commit instruction file được tạo.
- [ ] Tạo `.ai_docs/CONTEXT.md` với context responsibility, domain language, actors và durable invariants.
- [ ] Tạo ADR đầu tiên cho quyết định kiến trúc nền tảng.
- [ ] Dùng `/grill-me` cho feature lớn đầu tiên.
- [ ] Dùng `/to-prd` để tạo PRD.
- [ ] Dùng `/to-issues` để chia việc theo vertical slice.
- [ ] Dùng `/tdd` cho từng issue.

### 9.2. Checklist đưa skill vào project đã có

- [ ] Cài skill vào repo.
- [ ] Kiểm tra instruction file mới sinh.
- [ ] Dùng `/zoom-out` cho module quan trọng.
- [ ] Điền `.ai_docs/CONTEXT.md` từ code hiện tại.
- [ ] Tạo ADR cho quyết định lớn đã tồn tại.
- [ ] Ghi các vấn đề khó debug vào `.ai_docs/architecture-friction.md`.
- [ ] Dùng `/diagnose` cho bug hiện tại.
- [ ] Dùng `/improve-codebase-architecture` sau khi đã có đủ context.
- [ ] Chia refactor thành issue nhỏ bằng `/to-issues`.

### 9.3. Checklist trước khi giao việc cho AI agent

- [ ] Mục tiêu rõ ràng.
- [ ] Skill phù hợp đã được gọi.
- [ ] Có bối cảnh module hoặc issue.
- [ ] Có ràng buộc rõ.
- [ ] Có tiêu chí hoàn thành.
- [ ] Có test hoặc yêu cầu tạo feedback loop.
- [ ] Không yêu cầu rewrite rộng nếu chưa có plan.

## 10. Playbook Nhanh Theo Tình Huống

| Tình huống | Skill nên dùng | Prompt ngắn |
|---|---|---|
| Có ý tưởng feature nhưng chưa rõ | `/grill-me` | `/grill-me Hỏi tôi để làm rõ feature X trước khi viết PRD.` |
| Cần chốt thuật ngữ và quyết định | `/grill-with-docs` | `/grill-with-docs inspect Kiểm tra plan X với .ai_docs/CONTEXT.md và ADR; chỉ apply sau khi xác nhận.` |
| Muốn tạo tài liệu sản phẩm | `/to-prd` | `/to-prd Tạo PRD từ ngữ cảnh hiện tại.` |
| Muốn chia việc cho team/agent | `/to-issues` | `/to-issues Chia PRD này thành vertical slices.` |
| Muốn implement có test | `/tdd` | `/tdd Implement issue X bằng một lát nhỏ qua public interface.` |
| Có bug khó | `/diagnose` | `/diagnose Tạo feedback loop tái hiện bug X rồi sửa.` |
| Không hiểu code cũ | `/zoom-out` | `/zoom-out Lập bản đồ read-only module X với callers, interfaces và path:line evidence.` |
| Muốn cải thiện kiến trúc | `/improve-codebase-architecture` | `/improve-codebase-architecture Tìm cơ hội giảm coupling và tăng testability trong module X.` |
| Sắp kết thúc phiên | `/handoff` | `/handoff Tạo artifact đã kiểm chứng để phiên sau tiếp tục feature X.` |
| Muốn câu trả lời cực ngắn | `/caveman` | `/caveman Nén câu trả lời này nhưng giữ đầy đủ điều kiện, uncertainty và cảnh báo.` |
| Muốn thêm hoặc sửa skill trong repo | `/write-a-skill` | `/write-a-skill Cập nhật skill X, đồng bộ adapters và chạy validation.` |

## 11. Nguyên Tắc Vàng

1. **Context trước, code sau.** Với project lớn, hãy đầu tư vào `.ai_docs/CONTEXT.md` và ADR.
2. **Feedback loop trước, fix sau.** Bug khó phải có cách tái hiện.
3. **Vertical slice thay vì horizontal slice.** Mỗi issue nên demo được end-to-end.
4. **Test behavior, không test implementation.** Test qua public interface càng nhiều càng tốt.
5. **Refactor nhỏ, có regression test.** Không rewrite lớn khi chưa có test bảo vệ.
6. **Ghi lại friction.** Điểm đau hôm nay là input cho cải thiện kiến trúc ngày mai.
7. **Handoff khi phiên dài.** Đừng để ngữ cảnh chỉ nằm trong chat.

## 12. Mẫu Quy Trình Chuẩn

### Feature lớn

```text
/grill-me
→ /grill-with-docs inspect
→ /grill-with-docs apply khi cần persist quyết định
→ /to-prd
→ /to-issues
→ /tdd từng issue
→ /handoff
```

### Bug khó

```text
/diagnose
→ regression test
→ fix
→ ghi architecture friction nếu có
→ /to-issues nếu cần refactor tiếp
```

### Refactor kiến trúc

```text
/zoom-out
→ /grill-with-docs inspect rồi apply khi đã xác nhận
→ /improve-codebase-architecture
→ /to-issues
→ /tdd từng lát nhỏ
```

### Onboard agent vào codebase cũ

```text
/zoom-out module chính
→ /grill-with-docs inspect
→ /grill-with-docs apply để cập nhật CONTEXT/ADR đã xác nhận
→ /handoff cho phiên implement tiếp theo
```

## 13. Kết Luận

HQ Tech AI Skills hiệu quả nhất khi được dùng như một hệ thống làm việc, không phải một bộ lệnh rời rạc. Với project mới, dùng skill để thiết kế đúng từ đầu. Với project đã có, dùng skill để hiểu, ghi lại ngữ cảnh, debug có kỷ luật, rồi refactor từng bước.

Nếu team duy trì tốt `.ai_docs/CONTEXT.md`, `.ai_docs/adr/`, và `.ai_docs/architecture-friction.md`, mỗi lần AI agent quay lại project sẽ thông minh hơn, ít phá ngữ cảnh hơn, và làm việc gần với cách team thật sự suy nghĩ hơn.
