# SolutionForge — Sprint Plan & Commit Strategy

**AI Multi-Agent Cloud Solution Architect Copilot** — portfolio project cho application "AI Solution Architect" tại Cloud Kinetics.

Target: 7 tuần (linh hoạt nén còn 5 tuần nếu cần deadline apply sớm — xem ghi chú cuối mỗi sprint để biết phần nào cắt được).

---

## 0. Git & Commit Convention (đọc trước khi bắt đầu Sprint 1)

### Author identity — không bao giờ đổi
```bash
git config user.name "<tên thật của m>"
git config user.email "<email git của m>"
```
Giữ nguyên identity này cho MỌI commit. Không dùng `git commit --author="Claude <...>"`, không tạo user/bot account nào đứng tên AI. Author/committer luôn là m — vì đây là quyết định kiến trúc, review, debug của m, AI chỉ là công cụ.

### Đánh dấu AI-assisted mà không đổi author
Dùng **footer trailer mô tả** trong commit message (không dùng `Co-authored-by:` — trailer đó GitHub hiểu là human collaborator thật, sẽ hiện avatar/link account, gây hiểu nhầm). Format:

```
feat(agents): add requirements extractor with Bedrock function-calling

Parse raw customer brief into structured requirement schema
(functional/non-functional/constraints/budget signals).

AI-assisted: initial prompt design and boilerplate scaffolding with Claude.
Manual: schema validation logic, edge-case handling, unit tests.
```

Quy tắc: commit nào có AI hỗ trợ đáng kể → luôn có 2 dòng cuối `AI-assisted:` / `Manual:` ghi rõ phần nào AI làm, phần nào m tự làm/tự sửa. Commit thuần tay (config, docs nhỏ, fix typo...) thì không cần dòng này. Cách này khớp với hướng m vẫn hay dùng khi trả lời interview (nói rõ AI-assisted ở đâu, ownership kiến trúc/debug ở đâu) — git history và câu trả lời phỏng vấn sẽ khớp nhau, seniors sẽ đọc log thấy đúng như m kể.

Ngoài ra tạo 1 file `AI_USAGE.md` ở root repo, tóm tắt ngắn gọn: dùng AI ở giai đoạn nào (scaffolding, prompt drafting), không dùng ở giai đoạn nào (architecture decision, debugging, testing, deployment). File này để sẵn cho reviewer đọc trước khi hỏi, thể hiện chủ động minh bạch.

### Commit message format
Conventional Commits: `feat(scope): ...`, `fix(scope): ...`, `docs: ...`, `test: ...`, `chore: ...`, `refactor: ...`.

### Branch & merge strategy
Mỗi feature trong sprint = 1 branch (`feat/requirements-extractor`, `feat/architecture-designer`...). Trong branch, commit từng phần nhỏ theo thứ tự làm thật (không squash) — merge về `main` bằng **regular merge** (không squash), để giữ nguyên lịch sử incremental thật, vì đó chính xác là điều m muốn thể hiện: quá trình làm từng phần một, không phải 1 commit khổng lồ cuối cùng.

---

## Sprint 1 (Tuần 1) — Foundation + RAG Data Layer

**Mục tiêu:** repo chạy được, RAG pipeline index AWS reference docs xong, query thử ra kết quả đúng.

### Feature 1.1 — Repo scaffold & infra
- `chore: init backend FastAPI skeleton + poetry/requirements.txt`
- `chore: init frontend Next.js skeleton`
- `chore: add docker-compose (qdrant, backend, postgres for session state)`
- `chore: setup GitHub Actions skeleton (lint + placeholder test job)`
- `docs: add README with project pitch + architecture summary`

### Feature 1.2 — RAG ingestion pipeline (AWS reference docs)
- `feat(rag): add PDF/whitepaper loader for AWS Well-Architected docs`
- `feat(rag): add chunking + Bedrock Titan Embeddings pipeline` *(AI-assisted: embedding call boilerplate; Manual: chunk size tuning sau khi test thử)*
- `feat(rag): index chunks into Qdrant collection aws-reference`
- `test(rag): add retriever smoke test (query "serverless event processing" → check top-k relevance thủ công)`

**Cắt bớt nếu gấp deadline:** giới hạn nguồn RAG chỉ 3-5 whitepaper AWS quan trọng nhất (Well-Architected Framework, Serverless Lens, AI/ML Lens) thay vì index toàn bộ AWS docs — đủ để demo mà không tốn thời gian curation.

---

## Sprint 2 (Tuần 2) — Agent 1 + Agent 2

**Mục tiêu:** Requirements Extractor và Architecture Designer chạy được độc lập, nối được với nhau qua LangGraph.

### Feature 2.1 — Requirements Extractor agent
- `feat(agents): define structured requirement Pydantic schema`
- `feat(agents): add requirements extractor node (Bedrock function-calling)` *(AI-assisted / Manual — theo format ở mục 0)*
- `test(agents): add 3 fixture customer briefs + extractor unit tests`
- `feat(api): add POST /extract endpoint`

### Feature 2.2 — Architecture Designer agent (RAG-grounded)
- `feat(agents): add architecture designer node — retrieve từ Qdrant + reasoning chọn AWS service`
- `feat(agents): add citation tracking (mỗi service recommendation trỏ về chunk nguồn)`
- `test(agents): validate designer output trên 2-3 brief mẫu, review rationale bằng tay`

### Feature 2.3 — LangGraph orchestration wiring
- `feat(orchestrator): wire Extractor → Designer graph với LangGraph`
- `feat(orchestrator): add state schema + error handling giữa các node`
- `test(orchestrator): integration test full 2-node pipeline end-to-end`

**Cắt bớt nếu gấp:** bỏ citation tracking chi tiết ở 2.2, giữ lại rationale text thường là đủ cho demo.

---

## Sprint 3 (Tuần 3) — Agent 3 + Full Pipeline + API

**Mục tiêu:** pipeline 3-agent chạy end-to-end, có API, có streaming progress.

### Feature 3.1 — Proposal Writer agent
- `feat(agents): add proposal writer node — gộp extractor+designer output thành PoC one-pager`
- `feat(export): add Markdown → PDF export (reuse pattern từ pdf skill / weasyprint)`
- `test(agents): validate proposal output đọc được, đúng format cho 2-3 case mẫu`

### Feature 3.2 — Full pipeline wiring + API
- `feat(orchestrator): wire full 3-agent graph (Extractor → Designer → Proposal Writer)`
- `feat(api): add POST /generate-proposal (chạy full pipeline, trả về architecture + cost placeholder + proposal)`
- `test(api): end-to-end API test với 1 brief mẫu thật`

### Feature 3.3 — WebSocket streaming progress
- `feat(streaming): reuse WebSocket pattern từ P2 — stream trạng thái từng agent (extracting → designing → writing)`
- `test(streaming): verify client nhận đúng thứ tự event`

**Đây là mốc MVP quan trọng nhất** — nếu deadline gấp, dừng ở đây và Sprint 4-5 (cost estimator, diagram, frontend đẹp) có thể tối giản mạnh, vì pipeline 3-agent + API + streaming đã đủ để demo "tool tự động hoá công việc Solution Architect" như pitch ban đầu.

---

## Sprint 4 (Tuần 4) — Stretch: Cost Estimator + Diagram Generator

**Mục tiêu:** thêm 2 node làm output nhìn "production-grade" hơn thay vì chỉ text.

### Feature 4.1 — Cost Estimator node
- `feat(agents): add cost estimator node — gọi AWS Pricing API dựa trên services đã chọn`
- `feat(agents): add rough monthly cost aggregation logic`
- `test(agents): validate cost output với 2-3 kiến trúc mẫu, so sánh tay với AWS Calculator`

### Feature 4.2 — Diagram Generator node
- `feat(agents): add diagram generator node — sinh Mermaid/PlantUML từ Designer output`
- `feat(export): render Mermaid → PNG/SVG`
- `test(agents): visual check 3-4 diagram output`

### Feature 4.3 — Wire vào main graph
- `feat(orchestrator): mở rộng graph thành 5 node (song song Cost Estimator + Diagram Generator sau Designer)`
- `test(orchestrator): full 5-node integration test`

**Cắt bớt nếu gấp:** chỉ làm Diagram Generator (visual impact cao hơn khi demo/interview), bỏ Cost Estimator hoặc để version rất đơn giản (hardcode bảng giá 1 vài service phổ biến thay vì gọi Pricing API thật).

---

## Sprint 5 (Tuần 5) — Frontend Dashboard

**Mục tiêu:** giao diện demo được, không cần đẹp production nhưng phải chạy mượt live.

### Feature 5.1 — Input form
- `feat(frontend): add brief input form (text + PDF upload)`
- `feat(frontend): wire submit → call /generate-proposal`

### Feature 5.2 — Live progress view
- `feat(frontend): add WebSocket client, hiện trạng thái từng agent theo thời gian thực (reuse UI pattern từ P2 dashboard)`

### Feature 5.3 — Results view
- `feat(frontend): render diagram, cost table, proposal preview`
- `feat(frontend): add download button (PDF proposal + diagram image)`

**Cắt bớt nếu gấp:** bỏ qua polish UI, dùng component đơn giản — reviewer quan tâm pipeline/kiến trúc hơn là UI đẹp cho role Solution Architect.

---

## Sprint 6 (Tuần 6) — Production Deployment trên AWS

**Mục tiêu:** deploy thật, không chỉ chạy local/EC2 chay như các project cũ — đây là phần vá gap AWS đã nói ở lượt trước.

### Feature 6.1 — Containerize + deploy backend
- `chore(deploy): write production Dockerfile cho backend`
- `feat(deploy): deploy backend lên Lambda container image (hoặc ECS Fargate nếu cần chạy lâu do RAG/LangGraph blocking calls — chọn 1, ghi rõ lý do trong ARCHITECTURE.md)`

### Feature 6.2 — Frontend deploy
- `chore(deploy): deploy frontend lên Vercel hoặc S3+CloudFront`

### Feature 6.3 — CI/CD pipeline
- `feat(ci): mở rộng GitHub Actions — build, test, push image, deploy tự động khi merge vào main`

### Feature 6.4 — Secrets management
- `chore(security): move API keys/secrets sang AWS Secrets Manager hoặc SSM Parameter Store, remove khỏi .env commit`

**Không cắt phần này** — đây chính là mảnh còn thiếu nhất trong portfolio hiện tại của m so với JD, ưu tiên giữ dù các sprint khác có bị nén.

---

## Sprint 7 (Tuần 7) — Polish & Portfolio Packaging

**Mục tiêu:** repo sẵn sàng để gửi kèm CV, xem như 1 "solution accelerator" thật chứ không phải project sinh viên.

### Feature 7.1 — Documentation
- `docs: rewrite README theo giọng solution-accelerator (vấn đề khách hàng → giải pháp → kiến trúc → cách chạy thử)`
- `docs: add ARCHITECTURE.md kèm diagram tổng thể pipeline`
- `docs: finalize AI_USAGE.md`

### Feature 7.2 — Demo artifacts
- `docs: add sample-output/ — 1-2 case chạy end-to-end thật (vd brief "fraud detection system cho ngân hàng") lưu sẵn kết quả để show trực tiếp không cần chạy live lúc phỏng vấn`
- Quay video demo 3-5 phút (không cần commit, lưu riêng để gửi kèm application)

### Feature 7.3 — Final QA
- `test: nâng coverage cho các agent core lên mức chấp nhận được`
- `chore: lint + format toàn bộ repo`
- `chore: tag v1.0.0`

---

## Tóm tắt timeline

| Sprint | Nội dung | Ưu tiên nếu phải nén thời gian |
|---|---|---|
| 1 | RAG data layer | Giữ, giới hạn nguồn docs |
| 2 | Agent 1 + 2 | Giữ nguyên |
| 3 | Agent 3 + pipeline + API | **Mốc MVP — không cắt** |
| 4 | Cost Estimator + Diagram | Giữ Diagram, bỏ/đơn giản hoá Cost |
| 5 | Frontend | Có thể tối giản UI |
| 6 | AWS deployment | **Không cắt — vá gap AWS quan trọng nhất** |
| 7 | Polish & packaging | Giữ README + sample-output, video có thể làm sau cùng |

Nếu chỉ còn 5 tuần: gộp Sprint 4 vào cuối Sprint 3 (chỉ làm Diagram Generator), gộp Sprint 7 vào cuối Sprint 6.
