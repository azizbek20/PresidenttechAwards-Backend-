# Graph Report - project-analysis-skills-6b0083  (2026-12-07)

## Corpus Check
- 216 files · ~148,236 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 33 file(s) not represented in the graph (top: .xml 13, (none) 8, .properties 3)

## Summary
- 3159 nodes · 7886 edges · 157 communities (107 shown, 50 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 353 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d1b96d36`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ScreeningViewModelTest
- Multi-Analysis Client Flow
- Image Preprocessing
- Result Screen UI
- main
- Camera & Language UI
- ModuleType
- EyeDetectTheme
- Config & Mode Enforcement
- Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)
- Image Quality Gate
- analyze.py
- predict.py
- test_logging.py
- test_claude_eval.py
- Eye-Care Preferences & Reminders
- ScreeningHistoryEntity
- App Navigation Root
- History Screen UI
- PomodoroScreen.kt
- Screening ViewModel States
- typing
- get_settings
- Exam Persistence Queries
- Encrypted Room Database
- Analyzer Catalog
- Duplicate Retry Tests
- app/schemas.py
- MainActivity.kt
- Audit Regression Tests
- PupilHeuristicsTest
- predictAndAwait
- test_claude_engine.py
- Integration Auth Tests
- Bitmap Loading
- Error Detail Wire Tests
- Analyze Endpoint Tests
- Error Envelope Tests
- Rate Limit Tests
- PendingUploadRepository
- run_claude_eval.py
- typing
- Contract Auth Tests
- Predict Contract Tests
- base.py
- tests/conftest.py
- Focus Shift Exercise
- Eye Symmetry Analysis
- ScreeningHistoryDatabase
- Error Envelope Core
- Synthetic Test Images
- make_assessment
- IrisLandmarker.kt
- Superpowers Design Docs
- Follow-Dot Exercise
- ScreeningViewModel.kt
- DB Failure Contract Tests
- Model Unavailable Tests
- Static Serving Integration
- Pomodoro Timer
- FakeAnthropic
- Pomodoro Worker Tests
- Predict Step Failure Tests
- test_admin_key.py
- Database Key Provider
- Blink & Palm Exercise
- ExerciseType
- Screen Routes
- QualityLevel
- Admin Dashboard
- ScreeningViewModelTest.kt
- HistoryViewModel
- Screening History DAO
- limits.py
- Smoke Test Script
- Static Serving Contract
- Ungradable Wire Tests
- DB Failure Integration
- pathlib
- Reminder Worker Tests
- Engine Spy Safety Test
- Async Predict Tests
- Clean Code Principles
- Eye Side Labels
- _install_in_memory_crud
- test_storage_switch.py
- test_claude_http.py
- test_claude_wiring.py
- test_error_detail_is_string.py
- Stream Cap Regression
- POST /predict flow (11 steps)
- Model & Asset READMEs
- test_claude_analyzer.py
- Android PLAN.md (Keyingi ishlar rejasi)
- UploadWorker.kt
- AnalysisViewModel
- PredictResponse
- Komiljon's requests: analysis and proposed solution, version 3
- Prompts for Claude Code — Claude engine migration
- AnalysisConsentTest.kt
- EYE DETECT AI — Android integration guide
- Android AppConfig
- Demo Data Policy
- get_engine
- Common AppConfig
- iOS AppConfig
- Backend verify & run (backend/)
- Models: train → evaluate → ship
- CLAUDE.md — EYE DETECT AI
- main
- ReminderSettingsViewModel
- docker-compose.yml (api, admin, postgres services)
- Migration notes
- test_log_privacy.py
- Fundus
- get_type
- Migration plan — Claude vision engine + Vercel deployment
- PredictPolling
- ClaudeExternalEyeAnalyzer
- POST /api/v1/predict flow (11 steps)
- smoke_claude.sh
- _shim.py
- fakes/__init__.py
- EyeCareApp.kt
- PupilHeuristics
- .onCreate
- MainFlowTest.kt
- fundus_v2.md
- External-eye clinical model — dataset specification
- fundus_v1.md
- _FakeSession
- LocalePrefs
- Skin model crash test: result (2026-12-07)
- fewshot_input_tokens
- pg_client
- REVIEW_PROMPT.md
- decide() decision logic (threshold on server)
- FakeHistoryStore
- Eye Detect AI — Claude Code migration kit
- fake
- functions
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- _LoadedEngine
- test_non_ascii_api_key_comparison_does_not_raise
- jfif_with_thumbnail
- store_listing_visual_philosophy.md

## God Nodes (most connected - your core abstractions)
1. `upload()` - 111 edges
2. `FakeAnthropic` - 68 edges
3. `get_settings()` - 57 edges
4. `make_assessment()` - 56 edges
5. `EyeCarePreferencesRepository` - 42 edges
6. `ScreeningViewModelTest` - 39 edges
7. `Settings` - 38 edges
8. `run_screening()` - 35 edges
9. `build_client()` - 34 edges
10. `make_engine()` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Things that bite` --references--> `ScreeningHistoryDatabase`  [INFERRED]
  .claude/skills/android-build/SKILL.md → composeApp/src/androidMain/kotlin/com/eyedetect/ai/data/history/ScreeningHistoryDatabase.kt
- `3.7 `/predict/async` on Vercel (Phase 3)` --references--> `run_screening()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/api/predict.py
- `3.1 Request flow (`POST /api/v1/predict`, step numbers as in `predict.py`)` --references--> `decide_from_assessment()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/inference/decision.py
- `3.5 Decision (`decide_from_assessment()` in `app/inference/decision.py`, additive)` --references--> `decide_from_assessment()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/inference/decision.py
- `2. Issues to fix during the migration` --references--> `create_app()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/main.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **opencv headless fix applied in venv, Docker, CI** — backend_readme_opencv_trap, github_workflows_backend_ci_lint_job, github_workflows_backend_ci_test_job, backend_requirements [EXTRACTED 0.95]
- **Four parallel agent worktrees built on frozen kit** — backend_spec_v4_agent_a_inference, backend_spec_v4_agent_b_db, backend_spec_v4_agent_c_api, backend_spec_v4_agent_d_ops, backend_spec_v4_frozen_interface_kit [EXTRACTED 1.00]
- **Screening flow across Clean Architecture layers** — docs_superpowers_specs_2026_07_31_clean_architecture_refactor_design_screeningviewmodel, docs_superpowers_specs_2026_07_31_clean_architecture_refactor_design_submitscreeningusecase, docs_superpowers_specs_2026_07_31_clean_architecture_refactor_design_screeningrepository, docs_superpowers_specs_2026_07_31_clean_architecture_refactor_design_screeningresult [EXTRACTED 1.00]
- **Four parallel Phase 1 agents with disjoint ownership** — backend_spec_agent_a_inference, backend_spec_agent_b_db, backend_spec_agent_c_api, backend_spec_agent_d_ops [EXTRACTED 1.00]
- **PHI security hardening measures** — docs_superpowers_specs_2026_08_03_security_hardening_design_api_key_auth, docs_superpowers_specs_2026_08_03_security_hardening_design_network_security_config, docs_superpowers_specs_2026_08_03_security_hardening_design_http_logging_level, docs_superpowers_specs_2026_08_03_security_hardening_design_temp_file_cleanup [EXTRACTED 1.00]
- **SOLID principles** — clean_code_solid_dry_kiss_srp, clean_code_solid_dry_kiss_ocp, clean_code_solid_dry_kiss_lsp, clean_code_solid_dry_kiss_isp, clean_code_solid_dry_kiss_dip [EXTRACTED 1.00]
- **Predict safety invariants (quality gate, persistence, dedup)** — backend_spec_quality_gate, backend_spec_c10_strict_persistence, backend_spec_c14_idempotency_dedup, backend_spec_c3_ungradable_split_truth [INFERRED 0.85]
- **Android retry/health/detail behaviors driving backend contract** — plan_retry_resend_same_file, plan_health_ping_head, plan_http_error_detail_mapping, backend_spec_v4_c14_idempotency_dedup, backend_spec_v4_c16_head_root_health, backend_spec_v4_c15_error_detail_uzbek_string [INFERRED 0.95]

## Communities (157 total, 50 thin omitted)

### Community 2 - "Multi-Analysis Client Flow"
Cohesion: 0.08
Nodes (7): AnalysisApi, AnalysisFinding, AnalysisTypeInfo, AnalyzeResponse, KtorAnalysisApi, ApiClient, KtorApiService

### Community 3 - "Image Preprocessing"
Cohesion: 0.07
Nodes (34): _as_rgb_uint8(), display_copy(), load_rgb(), retina_crop(), to_model_input(), render(), _framed(), _jpeg() (+26 more)

### Community 4 - "Result Screen UI"
Cohesion: 0.09
Nodes (35): EyeSymmetryUiState, ClinicalDetailCard(), DisclaimerText(), ErrorState(), EyeSelector(), EyeSymmetryCard(), formatProbabilityPercent(), HeatCell() (+27 more)

### Community 5 - "main"
Cohesion: 0.15
Nodes (7): Lesions, load_images(), main(), metrics(), normalise(), predict(), seed_all()

### Community 7 - "ModuleType"
Cohesion: 0.13
Nodes (5): _build_preprocess(), _build_quality(), assess(), _StubFinder, _StubLoader

### Community 9 - "Config & Mode Enforcement"
Cohesion: 0.07
Nodes (24): Settings, MockEngine, decode_rgb(), blur_var(), test_all_fifteen_legacy_keys_present(), test_blurry_and_dark_fixtures_fail_their_gates(), test_decide_handles_none_prediction(), test_decide_threshold_is_inclusive() (+16 more)

### Community 10 - "Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)"
Cohesion: 0.15
Nodes (12): backend CLAUDE.md (agent rules), Two input domains reach engine.predict (RGB HWC vs normalised CHW), backend README.md, DERETFound_DR_APTOS2019 staged checkpoint (unvalidated), Device policy (cpu default, mps dev-only), SPEC.md (EYE DETECT AI Backend v4 spec), Agent A - inference (preprocess, quality, torch_engine, gradcam), Agent C - api (main, predict, exams, storage, security) (+4 more)

### Community 11 - "Image Quality Gate"
Cohesion: 0.11
Nodes (22): _as_rgb_uint8(), assess(), blur_variance(), mean_gray(), QualityReport, QualitySettings, _decode(), StubSettings (+14 more)

### Community 12 - "analyze.py"
Cohesion: 0.06
Nodes (23): AnalysisTypeOut, AnalyzeResponse, FindingOut, analyze(), _find_duplicate(), _findings(), get_analysis(), list_analyses() (+15 more)

### Community 13 - "predict.py"
Cohesion: 0.10
Nodes (22): _persist(), predict(), predict_async(), _read_capped(), run_screening(), _to_tensor(), _too_large_detail(), _utc_now() (+14 more)

### Community 14 - "test_logging.py"
Cohesion: 0.07
Nodes (42): create_app(), health(), purge_app_modules(), test_postgres_engine_hides_bound_values(), test_sql_errors_do_not_carry_bound_values(), _build_app(), _cleanup_app(), _named_handlers() (+34 more)

### Community 15 - "test_claude_eval.py"
Cohesion: 0.07
Nodes (83): _ClosableFake, ev(), FakeEngine, fundus_item(), good_summary(), _jpeg(), make_dataset(), make_settings() (+75 more)

### Community 16 - "Eye-Care Preferences & Reminders"
Cohesion: 0.07
Nodes (4): EyeCarePreferencesRepository, Keys, PomodoroWorker, ReminderWorker

### Community 18 - "App Navigation Root"
Cohesion: 0.14
Nodes (10): AnalysisResultContent(), AnalysisResultScreen(), DetailRow(), FindingRow(), newCaptureUri(), qualityLabel(), riskColor(), riskIcon() (+2 more)

### Community 19 - "History Screen UI"
Cohesion: 0.05
Nodes (7): HistoryEntryCard(), HistoryScreen(), localizedQuality(), PendingUploadCard(), decisionColor(), decisionIcon(), Sizing

### Community 21 - "Screening ViewModel States"
Cohesion: 0.10
Nodes (10): Error, FromFile, FromGalleryUri, Idle, Loading, Queued, ScreeningViewModel, Success (+2 more)

### Community 22 - "typing"
Cohesion: 0.07
Nodes (18): ExternalEyeAssessment, ExternalEyeFinding, FundusAssessment, assessment_json_schema(), ClaudeEngine, ClaudeOutputError, _close_schema(), _decodes_to() (+10 more)

### Community 23 - "get_settings"
Cohesion: 0.06
Nodes (23): engine_for(), get_settings(), auth_disabled(), warn_if_no_admin_key(), warn_if_unprotected(), InferenceEngine, configure_logging(), ready() (+15 more)

### Community 24 - "Exam Persistence Queries"
Cohesion: 0.09
Nodes (32): _lookup_replay(), find_by_idempotency_key(), find_recent_duplicate(), get_exam(), list_exams(), _newest_exam_within(), _select_by_patient_code(), PredictResponse (+24 more)

### Community 26 - "Analyzer Catalog"
Cohesion: 0.13
Nodes (13): Analyzer, colour_cue(), get_analyzer(), is_real_model_available(), MockAnalyzer, model_path(), OnnxAnalyzer, _softmax() (+5 more)

### Community 27 - "Duplicate Retry Tests"
Cohesion: 0.11
Nodes (15): engine_calls(), post(), test_a_different_patient_is_a_new_exam(), test_a_key_takes_precedence_over_the_fingerprint(), test_blank_patient_id_retry_keeps_the_generated_code(), test_blank_patient_id_retry_replays_the_same_exam(), test_blank_patient_id_retry_with_no_eye_also_replays(), test_blank_patient_id_still_separates_the_two_eyes() (+7 more)

### Community 28 - "app/schemas.py"
Cohesion: 0.19
Nodes (10): get_predict_status(), _load(), ErrorEnvelope, ExamSummary, TaskResponse, TaskStatusResponse, Backend ⇄ app wire contract, Checklist for any contract change (+2 more)

### Community 29 - "MainActivity.kt"
Cohesion: 0.08
Nodes (26): AppRoot(), AnalysisCaptureScreen(), AnalysisTypeScreen(), ScreenTitle(), CameraScreen(), CaptureReviewSheet(), FlashModeChip(), GalleryPickSheet() (+18 more)

### Community 30 - "Audit Regression Tests"
Cohesion: 0.11
Nodes (20): _assert_uzbek_detail(), _boom(), cyrillic_key_client(), shadow_client(), small_cap_client(), test_a_correct_key_still_works(), test_a_correct_non_ascii_key_is_accepted(), test_a_normal_upload_is_unaffected() (+12 more)

### Community 32 - "predictAndAwait"
Cohesion: 0.19
Nodes (4): ApiService, predictAndAwait(), PredictFailedException, PredictTimeoutException

### Community 33 - "test_claude_engine.py"
Cohesion: 0.12
Nodes (42): _bad_edema_case(), _bad_enum_case(), _bad_issue_case(), _bad_presence_case(), jpeg_bytes(), make_engine(), make_settings(), png_bytes() (+34 more)

### Community 34 - "Integration Auth Tests"
Cohesion: 0.11
Nodes (11): build_client(), keyed_client(), test_a_configured_key_logs_no_such_warning(), test_a_second_client_without_default_headers_is_anonymous(), test_api_paths_are_all_guarded(), test_auth_rejection_never_reaches_the_database(), test_comparison_is_constant_time(), test_every_open_path_answers_without_a_key() (+3 more)

### Community 36 - "Error Detail Wire Tests"
Cohesion: 0.29
Nodes (5): test_blank_patient_id_is_treated_as_missing(), test_generated_code_is_persisted_not_just_returned(), test_generated_codes_are_distinct_per_exam(), test_missing_patient_id_gets_a_server_code(), test_provided_patient_id_is_echoed_verbatim()

### Community 37 - "Analyze Endpoint Tests"
Cohesion: 0.20
Nodes (17): _photo(), _post(), shadow_client(), test_analyze_requires_api_key(), test_blurry_photo_is_ungradable(), test_dr_predict_contract_is_untouched(), test_duplicate_upload_replays_instead_of_creating(), test_every_type_returns_a_full_result() (+9 more)

### Community 38 - "Error Envelope Tests"
Cohesion: 0.17
Nodes (13): upload(), assert_envelope(), test_bad_eye_value_is_422(), test_empty_upload_is_invalid_image(), test_engine_failure_is_500_inference_error(), test_method_not_allowed_still_uses_the_envelope(), test_missing_file_part_is_a_string_detail_422(), test_no_error_response_ever_has_a_list_detail() (+5 more)

### Community 39 - "Rate Limit Tests"
Cohesion: 0.11
Nodes (16): _header(), RateLimitMiddleware, _assert_uzbek_429(), _scope(), test_429_still_carries_cors_headers(), test_a_different_client_ip_has_its_own_quota(), inner(), test_a_path_outside_the_prefix_is_never_limited() (+8 more)

### Community 41 - "run_claude_eval.py"
Cohesion: 0.08
Nodes (29): load_system_prompt(), _at_least(), _ci(), estimate_input_tokens(), evaluate(), bounded(), screen(), _held_out() (+21 more)

### Community 42 - "typing"
Cohesion: 0.06
Nodes (28): _read(), _persist(), analysis_to_wire(), create_analysis(), get_analysis(), list_analyses(), create_exam_with_result(), _create_patient_with_generated_code() (+20 more)

### Community 43 - "Contract Auth Tests"
Cohesion: 0.18
Nodes (11): anonymous(), test_correct_key_is_accepted(), test_exams_list_is_guarded_too(), test_head_root_answers_with_a_wrong_key(), test_head_root_answers_without_a_key(), test_health_is_open(), test_key_prefix_is_not_enough(), test_missing_key_is_401() (+3 more)

### Community 44 - "Predict Contract Tests"
Cohesion: 0.16
Nodes (15): body(), test_all_fifteen_legacy_keys_present(), test_body_validates_against_the_frozen_schema(), test_decision_and_quality_are_in_the_frozen_enums(), test_disclaimer_is_the_frozen_string(), test_exactly_seventeen_keys_and_nothing_invented(), test_eye_is_optional_and_echoed_as_null(), test_field_types() (+7 more)

### Community 45 - "base.py"
Cohesion: 0.10
Nodes (9): _build(), _connect_args(), dispose_engine(), get_engine(), get_session(), get_session_factory(), init_db(), _pool_args() (+1 more)

### Community 46 - "tests/conftest.py"
Cohesion: 0.12
Nodes (17): authed_client(), blurry_jpeg_bytes(), _build_app(), client(), dark_jpeg_bytes(), norefer_jpeg_bytes(), _purge_app_modules(), refer_jpeg_bytes() (+9 more)

### Community 47 - "Focus Shift Exercise"
Cohesion: 0.16
Nodes (8): Completed, FocusPhase, Far, Near, FocusShiftUiState, FocusShiftViewModel, Idle, Running

### Community 48 - "Eye Symmetry Analysis"
Cohesion: 0.20
Nodes (4): EyeSymmetryAnalyzer, EyeSymmetryResult, EyeSymmetrySample, EyeSymmetryAnalyzerTest

### Community 49 - "ScreeningHistoryDatabase"
Cohesion: 0.13
Nodes (5): Android app (composeApp/), Commands (run from repo root), local.properties (repo root, git-ignored, never commit), Things that bite, ScreeningHistoryDatabase

### Community 50 - "Error Envelope Core"
Cohesion: 0.18
Nodes (9): _detail_for(), _envelope(), _name_for(), register_handlers(), _api_error(), _http(), _unhandled(), _validation() (+1 more)

### Community 51 - "Synthetic Test Images"
Cohesion: 0.14
Nodes (11): Prediction, grade_for_mean(), mean_gray(), main(), blurry_jpeg(), calibrated_jpeg(), dark_jpeg(), encode_jpeg() (+3 more)

### Community 52 - "make_assessment"
Cohesion: 0.14
Nodes (30): Lesions, make_assessment(), assert_ungradable(), run(), test_graded_results_are_good_quality_and_ungradable_are_poor(), test_rule1_gate_failure_equals_the_frozen_decide(), test_rule1_gate_failure_text_is_the_generic_one(), test_rule1_no_assessment_equals_the_frozen_decide() (+22 more)

### Community 54 - "Superpowers Design Docs"
Cohesion: 0.14
Nodes (16): Release API URL Implementation Plan, checkReleaseSecrets Gradle guard task, RELEASE_API_URL local.properties setting, Security and PHI hardening implementation plan, Clean Architecture refactor design spec, Hilt NetworkModule, ScreeningRepository interface and ScreeningRepositoryImpl, ScreeningResult domain model and Decision enum (+8 more)

### Community 55 - "Follow-Dot Exercise"
Cohesion: 0.19
Nodes (6): runPhase(), Completed, FollowDotUiState, FollowDotViewModel, Idle, Running

### Community 57 - "DB Failure Contract Tests"
Cohesion: 0.26
Nodes (7): _explode(), test_a_retry_after_a_recovered_database_succeeds(), test_authenticated_mode_behaves_identically(), test_failure_detail_never_leaks_the_database_error(), test_no_verdict_is_returned_alongside_the_failure(), test_ungradable_persistence_failure_also_fails_the_request(), test_write_failure_is_500_persistence_error()

### Community 58 - "Model Unavailable Tests"
Cohesion: 0.17
Nodes (7): shadow_client(), test_demo_mode_readiness_is_200(), test_health_reports_the_model_as_not_loaded(), test_liveness_and_ping_still_answer(), test_no_mock_prediction_is_ever_served(), test_predict_is_503_model_unavailable(), test_readiness_is_503_without_a_verified_artifact()

### Community 59 - "Static Serving Integration"
Cohesion: 0.22
Nodes (9): created(), storage_root(), test_a_rejected_upload_leaves_no_file_behind(), test_an_ungradable_exam_writes_the_original_but_no_heatmap(), test_no_heatmap_file_is_written(), test_original_bytes_are_on_disk_unmodified(), test_png_upload_is_stored_with_a_png_extension(), test_served_bytes_equal_the_bytes_on_disk() (+1 more)

### Community 61 - "FakeAnthropic"
Cohesion: 0.16
Nodes (32): FakeAnthropic, assert_clean(), assert_lossless_copy(), cmyk_jpeg(), exif_blob(), header_segments(), insert_segment(), jpeg_with() (+24 more)

### Community 63 - "Predict Step Failure Tests"
Cohesion: 0.35
Nodes (10): _explode(), _explode_disk(), test_a_retry_after_a_recovered_dedup_lookup_succeeds(), test_dedup_failure_never_leaks_the_database_error(), test_dedup_lookup_failure_creates_no_exam(), test_dedup_lookup_failure_is_500_inference_error(), test_idempotency_lookup_failure_is_500_inference_error(), test_save_original_failure_creates_no_exam() (+2 more)

### Community 64 - "test_admin_key.py"
Cohesion: 0.15
Nodes (25): admin_warnings(), assert_forbidden(), _clean_env(), make_exam(), open_app(), _open(), paths(), secured() (+17 more)

### Community 66 - "Blink & Palm Exercise"
Cohesion: 0.21
Nodes (6): BlinkingRunning, BlinkPalmUiState, BlinkPalmViewModel, Completed, Idle, PalmingRunning

### Community 67 - "ExerciseType"
Cohesion: 0.14
Nodes (13): ExerciseStats, ExerciseType, BlinkPalm, FocusShift, FollowDot, isToday(), PomodoroPhase, BREAK (+5 more)

### Community 68 - "Screen Routes"
Cohesion: 0.13
Nodes (15): Screen, AnalysisCapture, AnalysisResult, AnalysisTypes, BlinkPalm, Camera, EyeCareMenu, FocusShift (+7 more)

### Community 69 - "QualityLevel"
Cohesion: 0.10
Nodes (8): QualityLevel, BAD, GOOD, WARN, EyeDetectionAnalyzer, EyePosition, FrameQuality, FrameQualityAnalyzer

### Community 70 - "Admin Dashboard"
Cohesion: 0.22
Nodes (5): _absolute(), fetch_exam(), fetch_exams(), _headers(), _table_row()

### Community 72 - "HistoryViewModel"
Cohesion: 0.20
Nodes (3): ScreeningHistoryEntity, HistoryViewModel, UploadScheduler

### Community 75 - "Smoke Test Script"
Cohesion: 0.26
Nodes (11): bold(), fail(), green(), pass(), predict(), red(), smoke_test.sh script, usage() (+3 more)

### Community 76 - "Static Serving Contract"
Cohesion: 0.14
Nodes (10): post_predict(), _post(), created(), test_client_filename_is_ignored(), test_image_url_round_trips_the_exact_bytes(), test_image_url_serves_the_original_jpeg(), test_media_is_named_from_the_server_exam_id(), test_refer_has_no_heatmap_url() (+2 more)

### Community 77 - "Ungradable Wire Tests"
Cohesion: 0.23
Nodes (7): blurry_body(), test_blurry_image_is_ungradable(), test_dark_image_is_also_ungradable(), test_no_heatmap_for_an_ungradable_image(), test_placeholders_are_non_null(), test_ungradable_body_still_validates(), test_ungradable_exam_reads_back_with_the_same_placeholders()

### Community 78 - "DB Failure Integration"
Cohesion: 0.23
Nodes (5): _explode(), test_a_read_failure_does_not_masquerade_as_persistence_error(), test_failed_write_leaves_no_exam_in_the_history(), test_media_written_before_a_failed_write_is_not_advertised(), test_retry_after_recovery_yields_exactly_one_row()

### Community 79 - "pathlib"
Cohesion: 0.12
Nodes (8): main(), _pixel_hash(), main(), download(), get_json(), main(), search(), main()

### Community 81 - "Engine Spy Safety Test"
Cohesion: 0.32
Nodes (5): _landmine(), test_blurry_image_never_reaches_the_engine(), test_dark_image_never_reaches_the_engine(), test_the_landmine_really_does_fire_on_a_gradable_image(), test_the_quality_gate_sees_the_full_image_not_the_crop()

### Community 82 - "Async Predict Tests"
Cohesion: 0.20
Nodes (11): _submit(), test_a_failing_dedup_lookup_is_500_inference_error(), test_a_resent_payload_replays_the_stored_exam(), test_async_flow_returns_the_same_wire_shape_as_sync(), test_bad_input_is_rejected_synchronously(), test_engine_failure_is_an_immediate_500_and_nothing_is_stored(), test_importing_the_app_does_not_import_celery(), test_invalid_eye_is_rejected_synchronously() (+3 more)

### Community 83 - "Clean Code Principles"
Cohesion: 0.12
Nodes (7): Agent A: inference (preprocess, quality, torch_engine, gradcam), InferenceEngine Protocol and get_engine factory, MockEngine (intensity-band deterministic), Quality gate before verdict, Clean Code, SOLID, DRY, KISS guide (Kotlin/Android), Code review checklist and AI assistant prompt, Test coverage (ScreeningViewModelTest, ApiServiceTest, UI tests)

### Community 84 - "Eye Side Labels"
Cohesion: 0.31
Nodes (5): Eye, LEFT, RIGHT, eyeLabel(), eyeShortLabel()

### Community 85 - "_install_in_memory_crud"
Cohesion: 0.24
Nodes (7): _build_crud(), _install_in_memory_crud(), create_exam_with_result(), find_by_idempotency_key(), find_recent_duplicate(), _fresh(), _wire_row()

### Community 86 - "test_storage_switch.py"
Cohesion: 0.11
Nodes (19): FakeBlob, blob_app(), BlobApp, png_bytes(), test_a_blob_failure_is_500_inference_error_and_nothing_is_stored(), test_a_replay_does_not_upload_again(), test_analyze_also_stores_in_blob(), test_async_flow_also_stores_in_blob() (+11 more)

### Community 87 - "test_claude_http.py"
Cohesion: 0.12
Nodes (13): ClaudeAPIError, _error_from(), call(), make_client(), test_key_is_not_in_the_client_repr(), test_no_anthropic_sdk_import_in_app_or_eval(), test_no_automatic_retry(), test_non_2xx_raises_with_status_and_error_type() (+5 more)

### Community 88 - "test_claude_wiring.py"
Cohesion: 0.17
Nodes (16): claude_app(), ClaudeApp, result_rows(), test_dark_image_makes_no_claude_call(), test_dedup_replay_makes_exactly_one_claude_call(), test_engine_failure_is_500_inference_error_and_nothing_is_stored(), test_graded_no_refer(), test_graded_refer_persists_the_assessment_and_the_model_version() (+8 more)

### Community 89 - "test_error_detail_is_string.py"
Cohesion: 0.35
Nodes (6): error_responses(), _explode(), test_every_error_path_returns_a_non_empty_string_detail(), test_inference_error_detail_is_a_string(), test_persistence_error_detail_is_a_string(), test_unauthorized_detail_is_a_string()

### Community 90 - "Stream Cap Regression"
Cohesion: 0.17
Nodes (9): MaxBodySizeMiddleware, test_raw_stream_cap_aborts_a_chunked_body(), never_called(), receive(), send(), test_raw_stream_cap_lets_a_small_body_through(), inner(), receive() (+1 more)

### Community 91 - "POST /predict flow (11 steps)"
Cohesion: 0.12
Nodes (14): Backend Spec v4 (Parallel Worktree Execution Plan), Agent B: db (models, base, crud bodies), CRUD frozen signatures (create_exam_with_result, find_recent_duplicate), DB schema (patients, exams, results, audit_log), decide() decision logic (REFER/NO_REFER/UNGRADABLE), Frozen interface kit (schemas, engine Protocol, CRUD signatures), Pilot-phase deferred items (C7: RLS, consent, outbox, MinIO), POST /predict flow (11 steps) (+6 more)

### Community 92 - "Model & Asset READMEs"
Cohesion: 0.17
Nodes (10): Android README (EYE DETECT AI app), Android stack (Compose, CameraX, Retrofit/OkHttp, Coil), Eye exercises, 20-20-20 reminder, Pomodoro, Result sharing via Intent.ACTION_SEND, Model training README, APTOS 2019 dataset, Diabetic retinopathy EfficientNet-B0 model (dr-effb0-aptos-idrid-v2), IDRiD dataset (official test split) (+2 more)

### Community 93 - "test_claude_analyzer.py"
Cohesion: 0.19
Nodes (16): external_eye_probs(), _analyzer(), _external_eye_type(), FakeClaudeClient, _payload(), _response(), test_app_lifespan_closes_claude_http_clients(), test_assess_accepts_all_classes_and_a_valid_gradable_result() (+8 more)

### Community 94 - "Android PLAN.md (Keyingi ishlar rejasi)"
Cohesion: 0.13
Nodes (16): Agent C: api (main, predict, exams, security, storage), Android client evidence appendix (file:line cites at f6e4a0c), Health endpoints (/health, /live, /ready), Android PLAN.md (Keyingi ishlar rejasi), X-API-Key authInterceptor, Compose back-stack navigation with rememberSaveable, ApiClient.ping() HEAD health check, friendly()/httpErrorMapping showing detail (+8 more)

### Community 96 - "AnalysisViewModel"
Cohesion: 0.14
Nodes (6): AnalysisUiState, AnalysisViewModel, Error, Idle, Loading, Success

### Community 97 - "PredictResponse"
Cohesion: 0.17
Nodes (6): PredictResponse, TaskResponse, TaskStatusResponse, FakePendingUploadStore, ApiService, SequencedFakeApiService

### Community 98 - "Komiljon's requests: analysis and proposed solution, version 3"
Cohesion: 0.10
Nodes (19): 0. What changed, and why, 1. Context, 2. What Komiljon asked for, 3. Facts, 4. What we can and can't do, 5. Solution, 6. Compliance (before any identifiable patient traffic), 7. External-eye screening (+11 more)

### Community 99 - "Prompts for Claude Code — Claude engine migration"
Cohesion: 0.11
Nodes (17): 1a. Tests (Sonnet / Haiku), 1b. Implementation (Opus), 1c. Review (reviewer model), 2a. Tests (Sonnet), 2b. Implementation (Opus), 2c. Review (reviewer model), 3a. Tests (Sonnet), 3b. Implementation (Opus) (+9 more)

### Community 100 - "AnalysisConsentTest.kt"
Cohesion: 0.14
Nodes (3): AnalysisConsentTest, NoOpAnalysisApi, AnalysisTypes

### Community 101 - "EYE DETECT AI — Android integration guide"
Cohesion: 0.12
Nodes (17): 10. Trying it out, 11. More, 1. Quick start, 2. Authentication, 3. Endpoints the app uses, 4.1 Request: `multipart/form-data`, 4.2 Async flow (recommended), 4.3 Sync flow (+9 more)

### Community 105 - "get_engine"
Cohesion: 0.09
Nodes (17): get_engine(), ModelUnavailable, UnavailableEngine, 3.10 Requirements (Phase 1), 3.11 Vercel files (Phase 3), 3.1 Request flow (`POST /api/v1/predict`, step numbers as in `predict.py`), 3.2 Config (`app/config.py`), 3.3 Engine (`app/inference/claude_engine.py`, new) (+9 more)

### Community 115 - "Backend verify & run (backend/)"
Cohesion: 0.29
Nodes (6): Backend verify & run (backend/), Docker parity (CI job 3), Non-negotiables (from CLAUDE.md §7), One-time environment (Python 3.11), Run locally, The gate (same order as .github/workflows/backend-ci.yml)

### Community 116 - "Models: train → evaluate → ship"
Cohesion: 0.40
Nodes (4): Hard rules, Models: train → evaluate → ship, Pipelines, Serving a real model

### Community 117 - "CLAUDE.md — EYE DETECT AI"
Cohesion: 0.50
Nodes (3): CLAUDE.md — EYE DETECT AI, graphify, Project skills (`.claude/skills/`)

### Community 118 - "main"
Cohesion: 0.15
Nodes (7): ExternalEyeDataset, load_images(), main(), metrics(), normalize(), predict(), seed_all()

### Community 120 - "docker-compose.yml (api, admin, postgres services)"
Cohesion: 0.21
Nodes (10): docker-compose.yml (api, admin, postgres services), compose admin service (streamlit), compose api service, compose postgres service (prod profile), Agent D - ops (Docker, admin, scripts, CI, README), Frozen interface kit (schemas, engine Protocol, crud signatures), backend-ci.yml workflow, CI docker build + compose smoke job (+2 more)

### Community 121 - "Migration notes"
Cohesion: 0.14
Nodes (12): 2026-11-21 — Phase 0, at `d339fc5` (kit commit on `main` @ `212f773`), 2026-11-21 — Phase 0, confirmed by grep of `tests/`, 2026-11-22 — local run with the real key (closes Phase 2's manual check), Baseline, Edit map, Eval results, Log privacy fixes (2026-12-07), Manual Claude checks (+4 more)

### Community 122 - "test_log_privacy.py"
Cohesion: 0.21
Nodes (6): _explode(), _rendered(), test_dedup_failure_log_has_no_photo_hash(), test_rate_limit_new_bucket_log_has_no_ip(), inner(), send()

### Community 124 - "Fundus"
Cohesion: 0.19
Nodes (6): Fundus, main(), metrics(), normalise(), predict(), seed_all()

### Community 125 - "get_type"
Cohesion: 0.19
Nodes (4): get_type(), _FakeIO, _FakeSession, test_thread_counts_are_explicit_so_onnxruntime_never_pins_cpu_affinity()

### Community 126 - "Migration plan — Claude vision engine + Vercel deployment"
Cohesion: 0.15
Nodes (12): overall_risk(), 0. Goal and scope, 10. For the Android developer (not backend work), 11. Phase 5 (later): `/analyze` through Claude, 1. Current state (audited), 2. Issues to fix during the migration, 5. New tests, 7. Verification layers (+4 more)

### Community 127 - "PredictPolling"
Cohesion: 0.40
Nodes (3): configureApi(), PredictPolling, ApiServiceTest

### Community 128 - "ClaudeExternalEyeAnalyzer"
Cohesion: 0.24
Nodes (5): ClaudeExternalEyeAnalyzer, ClaudeExternalEyeOutputError, _close_schema(), external_eye_json_schema(), test_external_eye_claude_schema_has_all_supported_classes()

### Community 129 - "POST /api/v1/predict flow (11 steps)"
Cohesion: 0.18
Nodes (5): Next phase deferred items (C7), Pointing a real phone at the backend (LAN IP, local.properties, ngrok), Android client (ApiClient, ScreeningViewModel), POST /api/v1/predict flow (11 steps), PredictResponse schema (15 legacy keys + request_id, mode)

### Community 130 - "smoke_claude.sh"
Cohesion: 0.42
Nodes (9): expect(), fail(), find_image(), green(), pass(), post(), red(), smoke_claude.sh script (+1 more)

### Community 137 - "fundus_v2.md"
Cohesion: 0.25
Nodes (7): Reference examples, Step 1 — What kind of image is this? (`image_type`), Step 2 — Can it be graded? (`gradable`, `quality_issues`), Step 3 — Lesion checklist (`lesions`), Step 4 — ICDR grade (`icdr_grade`), Step 5 — `referable_probability`, Step 6 — `rationale`

### Community 138 - "External-eye clinical model — dataset specification"
Cohesion: 0.25
Nodes (7): Consent and ethics, Expert review, External-eye clinical model — dataset specification, Image requirements, Manifest, Minimum validation gate, Required classes

### Community 139 - "fundus_v1.md"
Cohesion: 0.29
Nodes (6): Step 1 — What kind of image is this? (`image_type`), Step 2 — Can it be graded? (`gradable`, `quality_issues`), Step 3 — Lesion checklist (`lesions`), Step 4 — ICDR grade (`icdr_grade`), Step 5 — `referable_probability`, Step 6 — `rationale`

### Community 140 - "_FakeSession"
Cohesion: 0.29
Nodes (3): _build_db_base(), get_session(), _FakeSession

### Community 142 - "Skin model crash test: result (2026-12-07)"
Cohesion: 0.29
Nodes (6): Proposed next experiments (need the owner's OK), Ready-to-send message for Komiljon (Uzbek), Result: no crash, Skin model crash test: result (2026-12-07), What this tells us, What was run

### Community 143 - "fewshot_input_tokens"
Cohesion: 0.33
Nodes (4): fewshot_input_tokens(), load_fewshot_examples(), test_few_shot_token_estimate(), test_unsafe_prompt_version_never_reads_a_few_shot_dir()

### Community 145 - "REVIEW_PROMPT.md"
Cohesion: 0.33
Nodes (5): Output format, Rules, What to review, Where the code is, Your tasks

### Community 146 - "decide() decision logic (threshold on server)"
Cohesion: 0.40
Nodes (3): Agent B - db (models, base, crud bodies), DB schema (patients, exams, results, audit_log), decide() decision logic (threshold on server)

### Community 148 - "Eye Detect AI — Claude Code migration kit"
Cohesion: 0.40
Nodes (4): Before you show results to anyone, Eye Detect AI — Claude Code migration kit, How to use it, What is inside

### Community 150 - "functions"
Cohesion: 0.50
Nodes (3): maxDuration, functions, app/main.py

## Knowledge Gaps
- **56 isolated node(s):** `Idle`, `Loading`, `Error`, `Home`, `Patient` (+51 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 916 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `upload()` connect `Error Envelope Tests` to `test_logging.py`, `Duplicate Retry Tests`, `Audit Regression Tests`, `Integration Auth Tests`, `Error Detail Wire Tests`, `Analyze Endpoint Tests`, `Contract Auth Tests`, `Predict Contract Tests`, `DB Failure Contract Tests`, `Model Unavailable Tests`, `Static Serving Integration`, `Predict Step Failure Tests`, `test_admin_key.py`, `Static Serving Contract`, `Ungradable Wire Tests`, `DB Failure Integration`, `Engine Spy Safety Test`, `test_storage_switch.py`, `test_claude_wiring.py`, `test_error_detail_is_string.py`, `test_log_privacy.py`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **What connects `Idle`, `Loading`, `Error` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Multi-Analysis Client Flow` be split into smaller, more focused modules?**
  _Cohesion score 0.08250355618776671 - nodes in this community are weakly interconnected._
- **Why does `QualityLevel` connect `QualityLevel` to `Result Screen UI`, `Camera & Language UI`, `Eye Symmetry Analysis`, `History Screen UI`, `Screening ViewModel States`, `PupilHeuristicsTest`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Should `Image Preprocessing` be split into smaller, more focused modules?**
  _Cohesion score 0.07179487179487179 - nodes in this community are weakly interconnected._
- **Why does `ApiClient` connect `Multi-Analysis Client Flow` to `AnalysisViewModel`, `Result Screen UI`, `Screening ViewModel States`, `UploadWorker.kt`, `PredictPolling`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `Result Screen UI` be split into smaller, more focused modules?**
  _Cohesion score 0.0907103825136612 - nodes in this community are weakly interconnected._