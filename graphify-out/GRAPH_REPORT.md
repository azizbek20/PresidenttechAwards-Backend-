# Graph Report - project-analysis-skills-6b0083  (2026-12-08)

## Corpus Check
- 232 files · ~180,401 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 34 file(s) not represented in the graph (top: .xml 13, (none) 9, .properties 3)

## Summary
- 3515 nodes · 8982 edges · 167 communities (126 shown, 41 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 396 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fd04a2a7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_config_claude.py
- ApiClient.kt
- Image Preprocessing
- Result Screen UI
- main
- Camera & Language UI
- _shim.py
- EyeDetectTheme
- Config & Mode Enforcement
- PomodoroScreen.kt
- Image Quality Gate
- exams.py
- predict.py
- pytest
- test_claude_eval.py
- Eye-Care Preferences & Reminders
- ScreeningHistoryEntity
- AnalysisScreens.kt
- History Screen UI
- test_external_eye_eval.py
- prepare_external_eye_kaggle.py
- typing
- main.py
- Exam Persistence Queries
- Encrypted Room Database
- Analyzer Catalog
- Duplicate Retry Tests
- ResultHero.kt
- ReminderSettingsViewModel
- Audit Regression Tests
- PupilHeuristicsTest
- test_prepare_external_eye_kaggle.py
- test_claude_engine.py
- Integration Auth Tests
- Bitmap Loading
- test_logging.py
- ReminderWorker.kt
- Error Envelope Tests
- Rate Limit Tests
- PendingUploadRepository
- run_claude_eval.py
- analyze.py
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
- run_external_eye_eval.py
- DB Failure Contract Tests
- typing
- Static Serving Integration
- PomodoroViewModel.kt
- Frozen interface kit (schemas, engine Protocol, CRUD signatures)
- Pomodoro Worker Tests
- Predict Step Failure Tests
- test_admin_key.py
- Database Key Provider
- Blink & Palm Exercise
- ScreeningViewModel.kt
- Screen Routes
- QualityLevel
- Admin Dashboard
- ScreeningViewModelTest.kt
- UploadScheduler
- Screening History DAO
- Migration plan — Claude vision engine + Vercel deployment
- Smoke Test Script
- Static Serving Contract
- Ungradable Wire Tests
- DB Failure Integration
- pathlib
- Reminder Worker Tests
- Engine Spy Safety Test
- Diabetic retinopathy EfficientNet-B0 model (dr-effb0-aptos-idrid-v2)
- Clean Code Principles
- Eye Side Labels
- 4. DR screening
- test_storage_switch.py
- observability.py
- MainActivity.kt
- test_error_detail_is_string.py
- Stream Cap Regression
- POST /predict flow (11 steps)
- Model & Asset READMEs
- test_analyze.py
- Android PLAN.md (Keyingi ishlar rejasi)
- NotificationHelper
- AnalysisViewModel
- test_claude_http.py
- ClaudeHTTPClient
- Prompts for Claude Code — Claude engine migration
- Settings
- EYE DETECT AI — Android integration guide
- test_log_privacy.py
- Demo Data Policy
- decide
- Common AppConfig
- iOS AppConfig
- QualityLevel
- Backend verify & run (backend/)
- Models: train → evaluate → ship
- CLAUDE.md — EYE DETECT AI
- main
- Camera and quality control (FrameQualityAnalyzer)
- Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)
- upload
- config.py
- UploadScheduler.kt
- Fundus
- test_prepare_external_eye.py
- AnalysisConsentTest.kt
- analysis/schemas.py
- test_predict_async.py
- ApiClient
- smoke_claude.sh
- _payload
- test_latency.py
- EyeCareApp.kt
- PupilHeuristics
- ClaudeExternalEyeAnalyzer
- predictAndAwait
- fundus_v2.md
- External-eye clinical model — dataset specification
- fundus_v1.md
- Migration notes
- prepare_external_eye_mendeley.py
- RateLimitMiddleware
- _install_in_memory_crud
- .onCreate
- ClaudeAPIError
- Claude external-eye eval — 2026-12-08, claude-sonnet-5-5, external-eye-prompt-v1
- Prompt v1 vs v2: decision rule
- Eye Detect AI — Claude Code migration kit
- Agent C: api (main, predict, exams, security, storage)
- functions
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- Prompt v1 vs v2: decision under the approved rule (2026-12-08)
- Any
- _FakeSession
- store_listing_visual_philosophy.md
- .find_spec
- test_rate_limit_new_bucket_log_has_no_ip
- AboutScreen.kt
- fake
- Claude DR eval — 2026-12-08, claude-sonnet-5-5, prompt v1
- 2026-11-21 — Phase 0, confirmed by grep of `tests/`
- _build_preprocess
- test_importing_the_app_does_not_import_celery

## God Nodes (most connected - your core abstractions)
1. `upload()` - 118 edges
2. `FakeAnthropic` - 75 edges
3. `get_settings()` - 59 edges
4. `make_assessment()` - 59 edges
5. `Settings` - 42 edges
6. `EyeCarePreferencesRepository` - 42 edges
7. `run_screening()` - 39 edges
8. `ScreeningViewModelTest` - 39 edges
9. `build_client()` - 36 edges
10. `ScreeningViewModel` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Things that bite` --references--> `ScreeningHistoryDatabase`  [INFERRED]
  .claude/skills/android-build/SKILL.md → composeApp/src/androidMain/kotlin/com/eyedetect/ai/data/history/ScreeningHistoryDatabase.kt
- `3.7 `/predict/async` on Vercel (Phase 3)` --references--> `run_screening()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/api/predict.py
- `How to run` --references--> `prepare_jpeg()`  [INFERRED]
  backend/docs/EXTERNAL_EYE_EVAL.md → backend/app/inference/claude_engine.py
- `2. Issues to fix during the migration` --references--> `create_app()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/main.py
- `2026-11-22 — authentication review and admin key` --references--> `create_app()`  [INFERRED]
  backend/docs/NOTES.md → backend/app/main.py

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

## Communities (167 total, 41 thin omitted)

### Community 0 - "test_config_claude.py"
Cohesion: 0.21
Nodes (17): _clean_env(), keyless_shadow_client(), settings_cls(), test_claude_fields_read_their_env_names(), test_claude_is_an_accepted_model_source(), test_database_url_is_rewritten_for_psycopg(), test_demo_claude_is_allowed(), test_eye_storage_accepts_blob() (+9 more)

### Community 2 - "ApiClient.kt"
Cohesion: 0.12
Nodes (4): AnalysisFinding, AnalysisTypeInfo, AnalyzeResponse, KtorAnalysisApi

### Community 3 - "Image Preprocessing"
Cohesion: 0.07
Nodes (34): _as_rgb_uint8(), display_copy(), load_rgb(), retina_crop(), to_model_input(), render(), _framed(), _jpeg() (+26 more)

### Community 4 - "Result Screen UI"
Cohesion: 0.09
Nodes (34): EyeSymmetryUiState, AnalysisResultScreen(), DisclaimerText(), ErrorState(), EyeSelector(), EyeSymmetryCard(), formatProbabilityPercent(), HeatCell() (+26 more)

### Community 5 - "main"
Cohesion: 0.14
Nodes (7): Lesions, load_images(), main(), metrics(), normalise(), predict(), seed_all()

### Community 6 - "Camera & Language UI"
Cohesion: 0.07
Nodes (8): CameraScreen(), OnImageSavedCallback, CaptureReviewSheet(), fileLabel(), FlashModeChip(), GalleryPickSheet(), InfoBanner(), WarningBanner()

### Community 7 - "_shim.py"
Cohesion: 0.14
Nodes (6): _build_crud(), _build_gradcam(), _build_quality(), assess(), stubbed_modules(), _StubLoader

### Community 8 - "EyeDetectTheme"
Cohesion: 0.12
Nodes (3): EyeDetectTheme(), MainFlowTest, ResultScreenTest

### Community 9 - "Config & Mode Enforcement"
Cohesion: 0.13
Nodes (16): Prediction, grade_for_mean(), mean_gray(), MockEngine, decode_rgb(), blur_var(), test_blurry_and_dark_fixtures_fail_their_gates(), test_fixture_means_sit_clear_of_band_edges() (+8 more)

### Community 10 - "PomodoroScreen.kt"
Cohesion: 0.11
Nodes (15): DotTrackerCanvas(), ExerciseCompletionCard(), GameCard(), IntervalChipRow(), MenuCard(), TimerRing(), PrimaryButton(), TextActionButton() (+7 more)

### Community 11 - "Image Quality Gate"
Cohesion: 0.11
Nodes (22): _as_rgb_uint8(), assess(), blur_variance(), mean_gray(), QualityReport, QualitySettings, _decode(), StubSettings (+14 more)

### Community 12 - "exams.py"
Cohesion: 0.08
Nodes (18): fill_additive_keys(), require_api_key(), semaphore_for(), _detail(), get_exam(), _list(), list_exams(), require_admin_key() (+10 more)

### Community 13 - "predict.py"
Cohesion: 0.11
Nodes (13): _clean(), _lookup_replay(), _persist(), predict(), predict_async(), _read_capped(), run_screening(), _to_tensor() (+5 more)

### Community 14 - "pytest"
Cohesion: 0.17
Nodes (29): jpeg_bytes(), make_engine(), png_bytes(), run_assess(), sent_image(), test_bad_stop_reason_raises(), test_boundary_values_are_accepted(), test_builtin_timeout_propagates() (+21 more)

### Community 15 - "test_claude_eval.py"
Cohesion: 0.07
Nodes (84): _ClosableFake, ev(), fake(), FakeEngine, fundus_item(), good_summary(), _jpeg(), make_dataset() (+76 more)

### Community 17 - "ScreeningHistoryEntity"
Cohesion: 0.10
Nodes (5): ScreeningHistoryEntity, ScreeningHistoryRepository, ScreeningHistoryStore, HistoryViewModel, FakeHistoryStore

### Community 18 - "AnalysisScreens.kt"
Cohesion: 0.08
Nodes (12): AnalysisResultContent(), DetailRow(), FindingRow(), newCaptureUri(), qualityLabel(), riskColor(), riskIcon(), riskLabel() (+4 more)

### Community 19 - "History Screen UI"
Cohesion: 0.09
Nodes (9): DayStrip(), HistoryEntryCard(), HistoryScreen(), HistoryStatsRow(), lastDays(), localizedQuality(), PendingUploadCard(), startOfDay() (+1 more)

### Community 20 - "test_external_eye_eval.py"
Cohesion: 0.09
Nodes (33): ExternalEyeAssessment, ExternalEyeFinding, message_response(), _analyzer_with(), ev(), _jpeg_with_exif_comment(), make_external_eye_assessment(), make_settings() (+25 more)

### Community 21 - "prepare_external_eye_kaggle.py"
Cohesion: 0.19
Nodes (9): Candidate, clean(), label_for(), main(), sample(), scan(), write_outputs(), average_hash() (+1 more)

### Community 22 - "typing"
Cohesion: 0.07
Nodes (20): assessment_json_schema(), ClaudeEngine, ClaudeOutputError, _close_schema(), _decodes_to(), fewshot_blocks(), fewshot_input_tokens(), _image_block() (+12 more)

### Community 23 - "main.py"
Cohesion: 0.11
Nodes (7): auth_disabled(), warn_if_no_admin_key(), warn_if_unprotected(), configure_logging(), _CurrentStdoutHandler, lifespan(), _model_ok()

### Community 24 - "Exam Persistence Queries"
Cohesion: 0.09
Nodes (32): find_by_idempotency_key(), find_recent_duplicate(), get_exam(), list_exams(), _newest_exam_within(), _select_by_patient_code(), _wire(), PredictResponse (+24 more)

### Community 26 - "Analyzer Catalog"
Cohesion: 0.11
Nodes (17): Analyzer, colour_cue(), get_analyzer(), is_real_model_available(), MockAnalyzer, model_path(), OnnxAnalyzer, _softmax() (+9 more)

### Community 27 - "Duplicate Retry Tests"
Cohesion: 0.11
Nodes (15): engine_calls(), post(), test_a_different_patient_is_a_new_exam(), test_a_key_takes_precedence_over_the_fingerprint(), test_blank_patient_id_retry_keeps_the_generated_code(), test_blank_patient_id_retry_replays_the_same_exam(), test_blank_patient_id_retry_with_no_eye_also_replays(), test_blank_patient_id_still_separates_the_two_eyes() (+7 more)

### Community 28 - "ResultHero.kt"
Cohesion: 0.06
Nodes (19): drawEyeLayers(), drawLayer(), ease(), explodeAt(), EyeLayer, EyeLayersAnimation(), glowAt(), InfoTile() (+11 more)

### Community 30 - "Audit Regression Tests"
Cohesion: 0.09
Nodes (22): _assert_uzbek_detail(), _boom(), cyrillic_key_client(), _LoadedEngine, shadow_client(), small_cap_client(), test_a_correct_key_still_works(), test_a_correct_non_ascii_key_is_accepted() (+14 more)

### Community 32 - "test_prepare_external_eye_kaggle.py"
Cohesion: 0.33
Nodes (13): _img(), _labels(), prep(), _run(), test_csv_rows_point_at_renamed_copies(), test_exact_duplicates_and_cross_class_conflicts(), test_images_below_min_side_are_excluded(), test_label_map_is_fixed() (+5 more)

### Community 33 - "test_claude_engine.py"
Cohesion: 0.14
Nodes (38): FakeAnthropic, assert_clean(), assert_lossless_copy(), cmyk_jpeg(), exif_blob(), header_segments(), insert_segment(), jfif_with_thumbnail() (+30 more)

### Community 34 - "Integration Auth Tests"
Cohesion: 0.10
Nodes (12): build_client(), _open(), keyed_client(), test_a_configured_key_logs_no_such_warning(), test_a_second_client_without_default_headers_is_anonymous(), test_api_paths_are_all_guarded(), test_auth_rejection_never_reaches_the_database(), test_comparison_is_constant_time() (+4 more)

### Community 36 - "test_logging.py"
Cohesion: 0.15
Nodes (19): create_app(), _build_app(), _cleanup_app(), _is_app_line(), _named_handlers(), _probe_code(), _probe_lines(), _propagation_restored() (+11 more)

### Community 38 - "Error Envelope Tests"
Cohesion: 0.16
Nodes (12): assert_envelope(), test_bad_eye_value_is_422(), test_empty_upload_is_invalid_image(), test_engine_failure_is_500_inference_error(), test_method_not_allowed_still_uses_the_envelope(), test_missing_file_part_is_a_string_detail_422(), test_no_error_response_ever_has_a_list_detail(), test_oversized_upload_is_413() (+4 more)

### Community 39 - "Rate Limit Tests"
Cohesion: 0.16
Nodes (14): _assert_uzbek_429(), _scope(), test_429_still_carries_cors_headers(), test_a_different_client_ip_has_its_own_quota(), inner(), test_a_path_outside_the_prefix_is_never_limited(), inner(), send() (+6 more)

### Community 40 - "PendingUploadRepository"
Cohesion: 0.16
Nodes (3): PendingUploadRepository, PendingUploadStore, UploadWorker

### Community 41 - "run_claude_eval.py"
Cohesion: 0.08
Nodes (28): _at_least(), _ci(), estimate_input_tokens(), evaluate(), bounded(), screen(), _held_out(), ImageResult (+20 more)

### Community 42 - "analyze.py"
Cohesion: 0.05
Nodes (35): analyze(), _assess_external_eye(), _find_duplicate(), _findings(), _read(), _persist(), _utc_now(), analysis_to_wire() (+27 more)

### Community 43 - "Contract Auth Tests"
Cohesion: 0.18
Nodes (11): anonymous(), test_correct_key_is_accepted(), test_exams_list_is_guarded_too(), test_head_root_answers_with_a_wrong_key(), test_head_root_answers_without_a_key(), test_health_is_open(), test_key_prefix_is_not_enough(), test_missing_key_is_401() (+3 more)

### Community 44 - "Predict Contract Tests"
Cohesion: 0.16
Nodes (15): body(), test_all_fifteen_legacy_keys_present(), test_body_validates_against_the_frozen_schema(), test_decision_and_quality_are_in_the_frozen_enums(), test_disclaimer_is_the_frozen_string(), test_exactly_seventeen_keys_and_nothing_invented(), test_eye_is_optional_and_echoed_as_null(), test_field_types() (+7 more)

### Community 45 - "base.py"
Cohesion: 0.09
Nodes (11): _build(), _connect_args(), dispose_engine(), get_engine(), get_session(), get_session_factory(), init_db(), _pool_args() (+3 more)

### Community 46 - "tests/conftest.py"
Cohesion: 0.19
Nodes (8): authed_client(), blurry_jpeg_bytes(), _build_app(), client(), dark_jpeg_bytes(), norefer_jpeg_bytes(), _purge_app_modules(), text_file_bytes()

### Community 47 - "Focus Shift Exercise"
Cohesion: 0.16
Nodes (8): Completed, FocusPhase, Far, Near, FocusShiftUiState, FocusShiftViewModel, Idle, Running

### Community 48 - "Eye Symmetry Analysis"
Cohesion: 0.25
Nodes (4): EyeSymmetryAnalyzer, EyeSymmetryResult, EyeSymmetrySample, EyeSymmetryAnalyzerTest

### Community 49 - "ScreeningHistoryDatabase"
Cohesion: 0.13
Nodes (5): Android app (composeApp/), Commands (run from repo root), local.properties (repo root, git-ignored, never commit), Things that bite, ScreeningHistoryDatabase

### Community 50 - "Error Envelope Core"
Cohesion: 0.18
Nodes (9): _detail_for(), _envelope(), _name_for(), register_handlers(), _api_error(), _http(), _unhandled(), _validation() (+1 more)

### Community 51 - "Synthetic Test Images"
Cohesion: 0.20
Nodes (8): main(), blurry_jpeg(), calibrated_jpeg(), dark_jpeg(), encode_jpeg(), norefer_jpeg(), not_an_image(), refer_jpeg()

### Community 52 - "make_assessment"
Cohesion: 0.05
Nodes (73): FundusAssessment, Lesions, claude_app(), ClaudeApp, result_rows(), test_dark_image_makes_no_claude_call(), test_dedup_replay_makes_exactly_one_claude_call(), test_engine_failure_is_500_inference_error_and_nothing_is_stored() (+65 more)

### Community 54 - "Superpowers Design Docs"
Cohesion: 0.14
Nodes (16): Release API URL Implementation Plan, checkReleaseSecrets Gradle guard task, RELEASE_API_URL local.properties setting, Security and PHI hardening implementation plan, Clean Architecture refactor design spec, Hilt NetworkModule, ScreeningRepository interface and ScreeningRepositoryImpl, ScreeningResult domain model and Decision enum (+8 more)

### Community 55 - "Follow-Dot Exercise"
Cohesion: 0.19
Nodes (6): runPhase(), Completed, FollowDotUiState, FollowDotViewModel, Idle, Running

### Community 56 - "run_external_eye_eval.py"
Cohesion: 0.11
Nodes (20): _ci(), classify_assessment(), display_code(), evaluate(), bounded(), screen(), _fmt_num(), ImageResult (+12 more)

### Community 57 - "DB Failure Contract Tests"
Cohesion: 0.26
Nodes (7): _explode(), test_a_retry_after_a_recovered_database_succeeds(), test_authenticated_mode_behaves_identically(), test_failure_detail_never_leaks_the_database_error(), test_no_verdict_is_returned_alongside_the_failure(), test_ungradable_persistence_failure_also_fails_the_request(), test_write_failure_is_500_persistence_error()

### Community 58 - "typing"
Cohesion: 0.08
Nodes (11): shadow_client(), test_demo_mode_readiness_is_200(), test_health_reports_the_model_as_not_loaded(), test_liveness_and_ping_still_answer(), test_no_mock_prediction_is_ever_served(), test_predict_is_503_model_unavailable(), test_readiness_is_503_without_a_verified_artifact(), pg_client() (+3 more)

### Community 59 - "Static Serving Integration"
Cohesion: 0.22
Nodes (9): created(), storage_root(), test_a_rejected_upload_leaves_no_file_behind(), test_an_ungradable_exam_writes_the_original_but_no_heatmap(), test_no_heatmap_file_is_written(), test_original_bytes_are_on_disk_unmodified(), test_png_upload_is_stored_with_a_png_extension(), test_served_bytes_equal_the_bytes_on_disk() (+1 more)

### Community 60 - "PomodoroViewModel.kt"
Cohesion: 0.20
Nodes (5): PomodoroPhase, BREAK, FOCUS, PomodoroState, PomodoroViewModel

### Community 61 - "Frozen interface kit (schemas, engine Protocol, CRUD signatures)"
Cohesion: 0.25
Nodes (7): Backend Spec v4 (Parallel Worktree Execution Plan), Agent B: db (models, base, crud bodies), CRUD frozen signatures (create_exam_with_result, find_recent_duplicate), DB schema (patients, exams, results, audit_log), decide() decision logic (REFER/NO_REFER/UNGRADABLE), Frozen interface kit (schemas, engine Protocol, CRUD signatures), Pilot-phase deferred items (C7: RLS, consent, outbox, MinIO)

### Community 63 - "Predict Step Failure Tests"
Cohesion: 0.35
Nodes (10): _explode(), _explode_disk(), test_a_retry_after_a_recovered_dedup_lookup_succeeds(), test_dedup_failure_never_leaks_the_database_error(), test_dedup_lookup_failure_creates_no_exam(), test_dedup_lookup_failure_is_500_inference_error(), test_idempotency_lookup_failure_is_500_inference_error(), test_save_original_failure_creates_no_exam() (+2 more)

### Community 64 - "test_admin_key.py"
Cohesion: 0.16
Nodes (24): admin_warnings(), assert_forbidden(), _clean_env(), make_exam(), open_app(), paths(), secured(), settings() (+16 more)

### Community 66 - "Blink & Palm Exercise"
Cohesion: 0.23
Nodes (6): BlinkingRunning, BlinkPalmUiState, BlinkPalmViewModel, Completed, Idle, PalmingRunning

### Community 67 - "ScreeningViewModel.kt"
Cohesion: 0.09
Nodes (10): Error, FromFile, FromGalleryUri, Idle, Loading, Queued, ScreeningViewModel, Success (+2 more)

### Community 68 - "Screen Routes"
Cohesion: 0.12
Nodes (16): Screen, About, AnalysisCapture, AnalysisResult, AnalysisTypes, BlinkPalm, Camera, EyeCareMenu (+8 more)

### Community 70 - "Admin Dashboard"
Cohesion: 0.22
Nodes (5): _absolute(), fetch_exam(), fetch_exams(), _headers(), _table_row()

### Community 71 - "ScreeningViewModelTest.kt"
Cohesion: 0.05
Nodes (13): configureApi(), PredictPolling, PredictResponse, TaskResponse, TaskStatusResponse, AnalysisApiTest, ApiServiceTest, FakeApiService (+5 more)

### Community 74 - "Migration plan — Claude vision engine + Vercel deployment"
Cohesion: 0.11
Nodes (13): ModelUnavailable, UnavailableEngine, 0. Goal and scope, 10. For the Android developer (not backend work), 1. Current state (audited), 2. Issues to fix during the migration, 4. Tests that legitimately change, 5. New tests (+5 more)

### Community 75 - "Smoke Test Script"
Cohesion: 0.26
Nodes (11): bold(), fail(), green(), pass(), predict(), red(), smoke_test.sh script, usage() (+3 more)

### Community 76 - "Static Serving Contract"
Cohesion: 0.24
Nodes (8): created(), test_client_filename_is_ignored(), test_image_url_round_trips_the_exact_bytes(), test_image_url_serves_the_original_jpeg(), test_media_is_named_from_the_server_exam_id(), test_refer_has_no_heatmap_url(), test_static_mount_does_not_escape_the_storage_root(), test_unknown_media_path_is_404()

### Community 77 - "Ungradable Wire Tests"
Cohesion: 0.23
Nodes (7): blurry_body(), test_blurry_image_is_ungradable(), test_dark_image_is_also_ungradable(), test_no_heatmap_for_an_ungradable_image(), test_placeholders_are_non_null(), test_ungradable_body_still_validates(), test_ungradable_exam_reads_back_with_the_same_placeholders()

### Community 78 - "DB Failure Integration"
Cohesion: 0.20
Nodes (5): _explode(), test_a_read_failure_does_not_masquerade_as_persistence_error(), test_failed_write_leaves_no_exam_in_the_history(), test_media_written_before_a_failed_write_is_not_advertised(), test_retry_after_recovery_yields_exactly_one_row()

### Community 79 - "pathlib"
Cohesion: 0.13
Nodes (10): main(), _pixel_hash(), test_all_fifteen_legacy_keys_present(), test_golden_validates_against_frozen_schema(), main(), download(), get_json(), main() (+2 more)

### Community 81 - "Engine Spy Safety Test"
Cohesion: 0.32
Nodes (5): _landmine(), test_blurry_image_never_reaches_the_engine(), test_dark_image_never_reaches_the_engine(), test_the_landmine_really_does_fire_on_a_gradable_image(), test_the_quality_gate_sees_the_full_image_not_the_crop()

### Community 82 - "Diabetic retinopathy EfficientNet-B0 model (dr-effb0-aptos-idrid-v2)"
Cohesion: 0.29
Nodes (6): Model training README, APTOS 2019 dataset, Diabetic retinopathy EfficientNet-B0 model (dr-effb0-aptos-idrid-v2), IDRiD dataset (official test split), ISIC Archive CC-0/CC-BY skin dataset, Skin lesion EfficientNet-B0 ONNX model (skin-effb0-isic-ccby)

### Community 83 - "Clean Code Principles"
Cohesion: 0.20
Nodes (3): Clean Code, SOLID, DRY, KISS guide (Kotlin/Android), Code review checklist and AI assistant prompt, Test coverage (ScreeningViewModelTest, ApiServiceTest, UI tests)

### Community 84 - "Eye Side Labels"
Cohesion: 0.31
Nodes (5): Eye, LEFT, RIGHT, eyeLabel(), eyeShortLabel()

### Community 85 - "4. DR screening"
Cohesion: 0.40
Nodes (5): 4.1 Request: `multipart/form-data`, 4.2 Async flow (recommended), 4.3 Sync flow, 4.4 Timing and retries, 4. DR screening

### Community 86 - "test_storage_switch.py"
Cohesion: 0.11
Nodes (19): FakeBlob, blob_app(), BlobApp, png_bytes(), test_a_blob_failure_is_500_inference_error_and_nothing_is_stored(), test_a_replay_does_not_upload_again(), test_analyze_also_stores_in_blob(), test_async_flow_also_stores_in_blob() (+11 more)

### Community 87 - "observability.py"
Cohesion: 0.10
Nodes (9): bind(), _clean(), _error_code(), _header(), JsonLineFormatter, put(), RequestLogMiddleware, scrub() (+1 more)

### Community 88 - "MainActivity.kt"
Cohesion: 0.08
Nodes (15): ExerciseStats, ExerciseType, BlinkPalm, FocusShift, FollowDot, isToday(), ReminderSettings, AppRoot() (+7 more)

### Community 89 - "test_error_detail_is_string.py"
Cohesion: 0.35
Nodes (6): error_responses(), _explode(), test_every_error_path_returns_a_non_empty_string_detail(), test_inference_error_detail_is_a_string(), test_persistence_error_detail_is_a_string(), test_unauthorized_detail_is_a_string()

### Community 90 - "Stream Cap Regression"
Cohesion: 0.12
Nodes (10): BodyTooLarge, MaxBodySizeMiddleware, test_raw_stream_cap_aborts_a_chunked_body(), never_called(), receive(), send(), test_raw_stream_cap_lets_a_small_body_through(), inner() (+2 more)

### Community 91 - "POST /predict flow (11 steps)"
Cohesion: 0.22
Nodes (5): Agent A: inference (preprocess, quality, torch_engine, gradcam), InferenceEngine Protocol and get_engine factory, MockEngine (intensity-band deterministic), POST /predict flow (11 steps), Quality gate before verdict

### Community 92 - "Model & Asset READMEs"
Cohesion: 0.25
Nodes (7): PredictResponse schema (15 legacy keys + request_id, mode), Android README (EYE DETECT AI app), Android stack (Compose, CameraX, Retrofit/OkHttp, Coil), Eye exercises, 20-20-20 reminder, Pomodoro, Result sharing via Intent.ACTION_SEND, 3-screen flow (Patient, Camera, Result), Traffic-light result with confidence and Grad-CAM heatmap

### Community 93 - "test_analyze.py"
Cohesion: 0.20
Nodes (17): _photo(), _post(), shadow_client(), test_analyze_requires_api_key(), test_blurry_photo_is_ungradable(), test_dr_predict_contract_is_untouched(), test_duplicate_upload_replays_instead_of_creating(), test_every_type_returns_a_full_result() (+9 more)

### Community 94 - "Android PLAN.md (Keyingi ishlar rejasi)"
Cohesion: 0.18
Nodes (11): Android client evidence appendix (file:line cites at f6e4a0c), Android PLAN.md (Keyingi ishlar rejasi), Compose back-stack navigation with rememberSaveable, friendly()/httpErrorMapping showing detail, Network reliability (HTTP error mapping, retry, cancel, progress, health), Offline history (Room) and symmetry comparison, Release readiness (R8 minify, icon, build types, semver), Retry resends retained file (vm.retry) (+3 more)

### Community 96 - "AnalysisViewModel"
Cohesion: 0.13
Nodes (7): AnalysisUiState, AnalysisViewModel, Error, Idle, Loading, Success, AnalysisApi

### Community 97 - "test_claude_http.py"
Cohesion: 0.15
Nodes (11): call(), make_client(), test_key_is_not_in_the_client_repr(), test_no_anthropic_sdk_import_in_app_or_eval(), test_no_automatic_retry(), test_non_2xx_raises_with_status_and_error_type(), test_non_json_error_body_still_raises_cleanly(), test_per_call_timeout_is_applied() (+3 more)

### Community 98 - "ClaudeHTTPClient"
Cohesion: 0.13
Nodes (9): ClaudeHTTPClient, estimate_input_tokens(), main(), run(), save(), _meta(), _parse_args(), prompt_version_from_model_version() (+1 more)

### Community 99 - "Prompts for Claude Code — Claude engine migration"
Cohesion: 0.11
Nodes (17): 1a. Tests (Sonnet / Haiku), 1b. Implementation (Opus), 1c. Review (reviewer model), 2a. Tests (Sonnet), 2b. Implementation (Opus), 2c. Review (reviewer model), 3a. Tests (Sonnet), 3b. Implementation (Opus) (+9 more)

### Community 100 - "Settings"
Cohesion: 0.12
Nodes (6): Settings, 3.2 Config (`app/config.py`), Open decisions for the owner (2026-11-22), test_shadow_mode_refuses_the_mock_engine(), test_shadow_mode_requires_a_digest(), test_claude_defaults()

### Community 101 - "EYE DETECT AI — Android integration guide"
Cohesion: 0.15
Nodes (13): 10. Trying it out, 11. More, 1. Quick start, 2.1 Correlation headers (optional, recommended), 2. Authentication, 3. Endpoints the app uses, 5.1 Decision → UI, 5. Response: `PredictResponse` (+5 more)

### Community 102 - "test_log_privacy.py"
Cohesion: 0.18
Nodes (8): purge_app_modules(), _explode(), _rendered(), test_dedup_failure_log_has_no_photo_hash(), test_postgres_engine_hides_bound_values(), test_sql_errors_do_not_carry_bound_values(), test_postgres_engine_uses_the_small_serverless_pool(), test_sqlite_engine_keeps_its_setup()

### Community 105 - "decide"
Cohesion: 0.09
Nodes (26): decide(), decide_from_assessment(), DecisionResult, _rule_grade(), _ungradable(), 3.10 Requirements (Phase 1), 3.11 Vercel files (Phase 3), 3.1 Request flow (`POST /api/v1/predict`, step numbers as in `predict.py`) (+18 more)

### Community 110 - "QualityLevel"
Cohesion: 0.22
Nodes (6): QualityLevel, BAD, GOOD, WARN, FrameQuality, FrameQualityAnalyzer

### Community 115 - "Backend verify & run (backend/)"
Cohesion: 0.29
Nodes (6): Backend verify & run (backend/), Docker parity (CI job 3), Non-negotiables (from CLAUDE.md §7), One-time environment (Python 3.11), Run locally, The gate (same order as .github/workflows/backend-ci.yml)

### Community 116 - "Models: train → evaluate → ship"
Cohesion: 0.40
Nodes (4): Hard rules, Models: train → evaluate → ship, Pipelines, Serving a real model

### Community 117 - "CLAUDE.md — EYE DETECT AI"
Cohesion: 0.40
Nodes (4): CLAUDE.md — EYE DETECT AI, graphify, Project skills (`.claude/skills/`), pstack (vendored skill pack, `.claude/PSTACK.md`)

### Community 118 - "main"
Cohesion: 0.14
Nodes (7): ExternalEyeDataset, load_images(), main(), metrics(), normalize(), predict(), seed_all()

### Community 119 - "Camera and quality control (FrameQualityAnalyzer)"
Cohesion: 0.50
Nodes (3): Camera and quality control (FrameQualityAnalyzer), BitmapLoader.compressForUpload, PupilHeuristics with MediaPipe IrisLandmarker

### Community 120 - "Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)"
Cohesion: 0.06
Nodes (30): backend CLAUDE.md (agent rules), Two input domains reach engine.predict (RGB HWC vs normalised CHW), docker-compose.yml (api, admin, postgres services), compose admin service (streamlit), compose api service, compose postgres service (prod profile), backend README.md, DERETFound_DR_APTOS2019 staged checkpoint (unvalidated) (+22 more)

### Community 121 - "upload"
Cohesion: 0.19
Nodes (8): post_predict(), _post(), upload(), test_blank_patient_id_is_treated_as_missing(), test_generated_code_is_persisted_not_just_returned(), test_generated_codes_are_distinct_per_exam(), test_missing_patient_id_gets_a_server_code(), test_provided_patient_id_is_echoed_verbatim()

### Community 122 - "config.py"
Cohesion: 0.08
Nodes (17): engine_for(), get_predict_status(), _load(), get_settings(), InferenceEngine, health(), _storage_ok(), save_original() (+9 more)

### Community 124 - "Fundus"
Cohesion: 0.20
Nodes (6): Fundus, main(), metrics(), normalise(), predict(), seed_all()

### Community 125 - "test_prepare_external_eye.py"
Cohesion: 0.20
Nodes (17): _build_synthetic_tree(), _make_jpeg(), prep(), test_average_hash_identical_and_near_duplicate(), test_detect_near_duplicates_reports_reencoded_pair(), test_docstring_notes_no_patient_id(), test_extract_zip_safe_rejects_path_traversal(), test_find_class_root_direct_and_nested() (+9 more)

### Community 126 - "AnalysisConsentTest.kt"
Cohesion: 0.15
Nodes (3): AnalysisConsentTest, NoOpAnalysisApi, AnalysisTypes

### Community 127 - "analysis/schemas.py"
Cohesion: 0.24
Nodes (7): AnalysisTypeOut, AnalyzeResponse, FindingOut, get_analysis(), list_analyses(), _read(), list_types()

### Community 128 - "test_predict_async.py"
Cohesion: 0.24
Nodes (10): _submit(), test_a_failing_dedup_lookup_is_500_inference_error(), test_a_resent_payload_replays_the_stored_exam(), test_async_flow_returns_the_same_wire_shape_as_sync(), test_bad_input_is_rejected_synchronously(), test_engine_failure_is_an_immediate_500_and_nothing_is_stored(), test_invalid_eye_is_rejected_synchronously(), test_missing_eye_stays_null_instead_of_defaulting_to_right() (+2 more)

### Community 130 - "smoke_claude.sh"
Cohesion: 0.42
Nodes (9): expect(), fail(), find_image(), green(), pass(), post(), red(), smoke_claude.sh script (+1 more)

### Community 131 - "_payload"
Cohesion: 0.17
Nodes (17): recommendation(), external_eye_probs(), _analyzer(), _external_eye_type(), FakeClaudeClient, _payload(), _response(), test_app_lifespan_closes_claude_http_clients() (+9 more)

### Community 132 - "test_latency.py"
Cohesion: 0.25
Nodes (9): refer_jpeg_bytes(), _percentile(), _predict(), test_four_concurrent_predicts_each_finish_under_25s(), one(), test_mock_predict_p95_under_300ms(), test_the_semaphore_is_released_under_concurrency(), one() (+1 more)

### Community 135 - "ClaudeExternalEyeAnalyzer"
Cohesion: 0.12
Nodes (11): ClaudeExternalEyeAnalyzer, ClaudeExternalEyeOutputError, _close_schema(), external_eye_json_schema(), Data, External-eye evaluation, How to run, Results (2026-12-08) (+3 more)

### Community 136 - "predictAndAwait"
Cohesion: 0.13
Nodes (6): friendlyErrorMessage(), httpErrorMessage(), ApiService, predictAndAwait(), PredictFailedException, PredictTimeoutException

### Community 137 - "fundus_v2.md"
Cohesion: 0.25
Nodes (7): Reference examples, Step 1 — What kind of image is this? (`image_type`), Step 2 — Can it be graded? (`gradable`, `quality_issues`), Step 3 — Lesion checklist (`lesions`), Step 4 — ICDR grade (`icdr_grade`), Step 5 — `referable_probability`, Step 6 — `rationale`

### Community 138 - "External-eye clinical model — dataset specification"
Cohesion: 0.25
Nodes (7): Consent and ethics, Expert review, External-eye clinical model — dataset specification, Image requirements, Manifest, Minimum validation gate, Required classes

### Community 139 - "fundus_v1.md"
Cohesion: 0.29
Nodes (6): Step 1 — What kind of image is this? (`image_type`), Step 2 — Can it be graded? (`gradable`, `quality_issues`), Step 3 — Lesion checklist (`lesions`), Step 4 — ICDR grade (`icdr_grade`), Step 5 — `referable_probability`, Step 6 — `rationale`

### Community 140 - "Migration notes"
Cohesion: 0.13
Nodes (14): 2026-11-21 — Phase 0, at `d339fc5` (kit commit on `main` @ `212f773`), 2026-11-22 — local run with the real key (closes Phase 2's manual check), Baseline, Edit map, Eval results, Log privacy fixes (2026-12-07), Manual Claude checks, Migration notes (+6 more)

### Community 141 - "prepare_external_eye_mendeley.py"
Cohesion: 0.15
Nodes (14): CleanResult, detect_near_duplicates(), extract_zip_safe(), find_class_root(), ImageRecord, is_augmented_name(), main(), _parse_args() (+6 more)

### Community 143 - "_install_in_memory_crud"
Cohesion: 0.31
Nodes (6): _install_in_memory_crud(), create_exam_with_result(), find_by_idempotency_key(), find_recent_duplicate(), _fresh(), _wire_row()

### Community 145 - "ClaudeAPIError"
Cohesion: 0.14
Nodes (5): ClaudeAPIError, _error_from(), log_claude_call(), outcome_of(), test_a_cancelled_call_is_its_own_outcome()

### Community 146 - "Claude external-eye eval — 2026-12-08, claude-sonnet-5-5, external-eye-prompt-v1"
Cohesion: 0.25
Nodes (7): Abnormal vs normal (in-catalogue only), Claude external-eye eval — 2026-12-08, claude-sonnet-5-5, external-eye-prompt-v1, Confusion matrix (rows = true code, columns = outcome), Limitations, Out-of-catalogue predictions (`Uveitis` -> `out_of_catalogue`), Strict per-class metrics (in-catalogue only), Ungradable rate, latency, tokens, and cost

### Community 147 - "Prompt v1 vs v2: decision rule"
Cohesion: 0.25
Nodes (7): After the decision, Counting (strict), Decision, in order, Prompt v1 vs v2: decision rule, The run, What the report must show, Why a rule first

### Community 148 - "Eye Detect AI — Claude Code migration kit"
Cohesion: 0.40
Nodes (4): Before you show results to anyone, Eye Detect AI — Claude Code migration kit, How to use it, What is inside

### Community 149 - "Agent C: api (main, predict, exams, security, storage)"
Cohesion: 0.40
Nodes (5): Agent C: api (main, predict, exams, security, storage), Health endpoints (/health, /live, /ready), X-API-Key authInterceptor, ApiClient.ping() HEAD health check, Backend config via local.properties (API_KEY, API_BASE_URL)

### Community 150 - "functions"
Cohesion: 0.50
Nodes (3): maxDuration, functions, app/main.py

### Community 153 - "Prompt v1 vs v2: decision under the approved rule (2026-12-08)"
Cohesion: 0.25
Nodes (7): How sure this is, Next steps (the rule's "After the decision"), Paired comparison, per class, Per prompt (strict counting), Prompt v1 vs v2: decision under the approved rule (2026-12-08), Same images, same path, The rule, step by step

### Community 154 - "Any"
Cohesion: 0.20
Nodes (8): get_engine(), _bad_edema_case(), _bad_enum_case(), _bad_issue_case(), _bad_presence_case(), make_settings(), test_get_engine_returns_a_claude_engine_for_the_claude_source(), _walk()

### Community 155 - "_FakeSession"
Cohesion: 0.29
Nodes (3): _build_db_base(), get_session(), _FakeSession

### Community 158 - "test_rate_limit_new_bucket_log_has_no_ip"
Cohesion: 0.40
Nodes (3): test_rate_limit_new_bucket_log_has_no_ip(), inner(), send()

### Community 159 - "AboutScreen.kt"
Cohesion: 0.10
Nodes (4): AppConfig, AboutCard(), AboutScreen(), LanguagePicker()

### Community 164 - "2026-11-21 — Phase 0, confirmed by grep of `tests/`"
Cohesion: 0.40
Nodes (4): 2026-11-21 — Phase 0, confirmed by grep of `tests/`, Test impact, install(), test_demo_defaults_are_safe()

## Knowledge Gaps
- **57 isolated node(s):** `Idle`, `Loading`, `Error`, `Home`, `Patient` (+52 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1015 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `upload()` connect `upload` to `test_config_claude.py`, `Duplicate Retry Tests`, `Audit Regression Tests`, `Integration Auth Tests`, `test_logging.py`, `Error Envelope Tests`, `Contract Auth Tests`, `Predict Contract Tests`, `make_assessment`, `DB Failure Contract Tests`, `typing`, `Static Serving Integration`, `Predict Step Failure Tests`, `test_admin_key.py`, `Static Serving Contract`, `Ungradable Wire Tests`, `DB Failure Integration`, `Engine Spy Safety Test`, `test_storage_switch.py`, `test_error_detail_is_string.py`, `test_analyze.py`, `test_log_privacy.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **What connects `Idle`, `Loading`, `Error` to the rest of the system?**
  _57 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `ApiClient.kt` be split into smaller, more focused modules?**
  _Cohesion score 0.12307692307692308 - nodes in this community are weakly interconnected._
- **Why does `ScreeningViewModel` connect `ScreeningViewModel.kt` to `Result Screen UI`, `Camera & Language UI`, `ScreeningViewModelTest.kt`, `PendingUploadRepository`, `PomodoroScreen.kt`, `Eye Symmetry Analysis`, `ScreeningHistoryEntity`, `MainActivity.kt`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `Image Preprocessing` be split into smaller, more focused modules?**
  _Cohesion score 0.07219662058371736 - nodes in this community are weakly interconnected._
- **Why does `QualityLevel` connect `QualityLevel` to `ScreeningViewModel.kt`, `Result Screen UI`, `QualityLevel`, `Camera & Language UI`, `PupilHeuristics`, `ScreeningViewModelTest.kt`, `Eye Symmetry Analysis`, `History Screen UI`, `PupilHeuristicsTest`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `Result Screen UI` be split into smaller, more focused modules?**
  _Cohesion score 0.08688524590163935 - nodes in this community are weakly interconnected._