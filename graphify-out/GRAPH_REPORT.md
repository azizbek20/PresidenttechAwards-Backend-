# Graph Report - project-analysis-skills-6b0083  (2026-12-09)

## Corpus Check
- 235 files · ~181,561 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 34 file(s) not represented in the graph (top: .xml 13, (none) 9, .properties 3)

## Summary
- 3548 nodes · 9094 edges · 172 communities (123 shown, 49 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 396 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `de75ccaf`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- EyeCareComponents.kt
- ApiClient.kt
- Image Preprocessing
- EyeComponents.kt
- main
- Camera & Language UI
- _shim.py
- EyeDetectTheme
- Config & Mode Enforcement
- PomodoroScreen.kt
- Image Quality Gate
- exams.py
- predict.py
- ResultScreen.kt
- test_claude_eval.py
- Eye-Care Preferences & Reminders
- ScreeningHistoryEntity
- AnalysisScreens.kt
- History Screen UI
- upload
- ScreeningViewModel.kt
- claude_engine.py
- get_settings
- Exam Persistence Queries
- Encrypted Room Database
- Analyzer Catalog
- Duplicate Retry Tests
- ResultHero.kt
- ExerciseType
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
- test_structured_logging.py
- IrisLandmarker.kt
- Superpowers Design Docs
- Follow-Dot Exercise
- run_external_eye_eval.py
- DB Failure Contract Tests
- test_model_unavailable.py
- Static Serving Integration
- PomodoroViewModel.kt
- Frozen interface kit (schemas, engine Protocol, CRUD signatures)
- Pomodoro Worker Tests
- Predict Step Failure Tests
- test_admin_key.py
- Database Key Provider
- Blink & Palm Exercise
- models.py
- Screen Routes
- QualityLevel
- Admin Dashboard
- ScreeningViewModelTest.kt
- make_assessment
- Screening History DAO
- ScreeningViewModelTest
- Smoke Test Script
- Static Serving Contract
- Ungradable Wire Tests
- DB Failure Integration
- test_report.py
- Reminder Worker Tests
- Engine Spy Safety Test
- Diabetic retinopathy EfficientNet-B0 model (dr-effb0-aptos-idrid-v2)
- Clean Code Principles
- Eye Side Labels
- 4. DR screening
- test_storage_switch.py
- observability.py
- test_analyze.py
- test_error_detail_is_string.py
- Stream Cap Regression
- POST /predict flow (11 steps)
- Model & Asset READMEs
- test_analyze.py
- Android PLAN.md (Keyingi ishlar rejasi)
- NotificationHelper
- AnalysisViewModel
- test_claude_http.py
- test_claude_wiring.py
- Prompts for Claude Code — Claude engine migration
- AnalysisConsentTest.kt
- EYE DETECT AI — Android integration guide
- MainActivity.kt
- Demo Data Policy
- Settings
- Common AppConfig
- iOS AppConfig
- QualityLevel
- Backend verify & run (backend/)
- Models: train → evaluate → ship
- CLAUDE.md — EYE DETECT AI
- train_external_eye.py
- Camera and quality control (FrameQualityAnalyzer)
- Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)
- main
- test_predict_async.py
- UploadScheduler.kt
- Migration notes
- analysis_crud.py
- claude_analyzer.py
- ReminderSettingsViewModel
- prepare_external_eye_kaggle.py
- Migration plan — Claude vision engine + Vercel deployment
- smoke_claude.sh
- .onCreate
- assertequals
- EyeCareApp.kt
- PupilHeuristics
- External-eye evaluation
- PredictResponse
- fundus_v2.md
- External-eye clinical model — dataset specification
- fundus_v1.md
- Prompt v1 vs v2: decision rule
- train_skin.py
- Prompt v1 vs v2: decision under the approved rule (2026-12-08)
- test_latency.py
- _appkit.py
- external_eye_probs
- db
- test_log_privacy.py
- Eye Detect AI — Claude Code migration kit
- Agent C: api (main, predict, exams, security, storage)
- functions
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- ClaudeExternalEyeAnalyzer
- Claude DR eval — 2026-12-08, claude-sonnet-5-5, prompt v1
- build_client
- store_listing_visual_philosophy.md
- PredictPolling
- predictAndAwait
- ClaudeEngine
- ApiClient
- ErrorMessages.kt
- AnalysisApi
- fetch_skin.py
- AnalyzeResponse
- _FakeSession
- limits.py
- FakeHistoryStore
- buildconfig
- PendingUploadStore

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
- `What runs` --references--> `ClaudeExternalEyeAnalyzer`  [INFERRED]
  backend/docs/EXTERNAL_EYE_EVAL.md → backend/app/analysis/claude_analyzer.py
- `3.7 `/predict/async` on Vercel (Phase 3)` --references--> `run_screening()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/api/predict.py
- `How to run` --references--> `prepare_jpeg()`  [INFERRED]
  backend/docs/EXTERNAL_EYE_EVAL.md → backend/app/inference/claude_engine.py
- `2. Issues to fix during the migration` --references--> `create_app()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/main.py

## Import Cycles
- None detected.

## Communities (172 total, 49 thin omitted)

### Community 0 - "EyeCareComponents.kt"
Cohesion: 0.10
Nodes (7): DotTrackerCanvas(), GameCard(), IntervalChipRow(), MenuCard(), TimerRing(), LanguagePicker(), Sizing

### Community 3 - "Image Preprocessing"
Cohesion: 0.07
Nodes (35): _to_tensor(), _as_rgb_uint8(), display_copy(), load_rgb(), retina_crop(), to_model_input(), render(), _framed() (+27 more)

### Community 4 - "EyeComponents.kt"
Cohesion: 0.07
Nodes (19): EyeSelector(), HeatCell(), InfoBanner(), isBelowOnePercent(), PatientIdField(), qualityColor(), QualityLevel, BAD (+11 more)

### Community 5 - "main"
Cohesion: 0.17
Nodes (7): Lesions, load_images(), main(), metrics(), normalise(), predict(), seed_all()

### Community 6 - "Camera & Language UI"
Cohesion: 0.08
Nodes (7): CameraScreen(), OnImageSavedCallback, CaptureReviewSheet(), fileLabel(), FlashModeChip(), GalleryPickSheet(), WarningBanner()

### Community 7 - "_shim.py"
Cohesion: 0.05
Nodes (18): _build_crud(), _build_db_base(), get_session(), _build_gradcam(), _build_preprocess(), _build_quality(), assess(), _FakeSession (+10 more)

### Community 8 - "EyeDetectTheme"
Cohesion: 0.12
Nodes (3): EyeDetectTheme(), MainFlowTest, ResultScreenTest

### Community 9 - "Config & Mode Enforcement"
Cohesion: 0.13
Nodes (13): grade_for_mean(), mean_gray(), MockEngine, decode_rgb(), blur_var(), test_blurry_and_dark_fixtures_fail_their_gates(), test_fixture_means_sit_clear_of_band_edges(), test_mock_band_contract() (+5 more)

### Community 10 - "PomodoroScreen.kt"
Cohesion: 0.10
Nodes (4): DataConsentGate(), openUrl(), ReportAiButton(), Spacing

### Community 11 - "Image Quality Gate"
Cohesion: 0.10
Nodes (23): _as_rgb_uint8(), assess(), blur_variance(), mean_gray(), QualityReport, QualitySettings, _decode(), StubSettings (+15 more)

### Community 12 - "exams.py"
Cohesion: 0.12
Nodes (15): fill_additive_keys(), _detail(), get_exam(), _list(), list_exams(), get_predict_status(), _load(), ErrorEnvelope (+7 more)

### Community 13 - "predict.py"
Cohesion: 0.10
Nodes (14): _clean(), _persist(), predict(), predict_async(), _read_capped(), run_screening(), _too_large_detail(), _utc_now() (+6 more)

### Community 14 - "ResultScreen.kt"
Cohesion: 0.14
Nodes (31): EyeSymmetryUiState, AnalysisResultScreen(), ErrorState(), EyeSymmetryCard(), formatProbabilityPercent(), HeatmapCard(), LoadingState(), PupilHeuristicCard() (+23 more)

### Community 15 - "test_claude_eval.py"
Cohesion: 0.07
Nodes (84): _ClosableFake, ev(), fake(), FakeEngine, fundus_item(), good_summary(), _jpeg(), make_dataset() (+76 more)

### Community 17 - "ScreeningHistoryEntity"
Cohesion: 0.14
Nodes (4): ScreeningHistoryEntity, ScreeningHistoryRepository, ScreeningHistoryStore, HistoryViewModel

### Community 18 - "AnalysisScreens.kt"
Cohesion: 0.12
Nodes (14): AnalysisCaptureScreen(), AnalysisResultContent(), AnalysisTypeScreen(), DetailRow(), FindingRow(), newCaptureUri(), qualityLabel(), riskColor() (+6 more)

### Community 19 - "History Screen UI"
Cohesion: 0.10
Nodes (9): DayStrip(), HistoryEntryCard(), HistoryScreen(), HistoryStatsRow(), lastDays(), localizedQuality(), PendingUploadCard(), startOfDay() (+1 more)

### Community 20 - "upload"
Cohesion: 0.10
Nodes (33): ExternalEyeAssessment, ExternalEyeFinding, message_response(), _analyzer_with(), ev(), _jpeg_with_exif_comment(), make_external_eye_assessment(), make_settings() (+25 more)

### Community 21 - "ScreeningViewModel.kt"
Cohesion: 0.10
Nodes (10): Error, FromFile, FromGalleryUri, Idle, Loading, Queued, ScreeningViewModel, Success (+2 more)

### Community 22 - "claude_engine.py"
Cohesion: 0.14
Nodes (9): FundusAssessment, Lesions, assessment_json_schema(), _close_schema(), fewshot_blocks(), _image_block(), load_system_prompt(), _secret() (+1 more)

### Community 23 - "get_settings"
Cohesion: 0.05
Nodes (30): engine_for(), require_api_key(), semaphore_for(), require_admin_key(), get_settings(), RequestLogMiddleware, auth_disabled(), verify_api_key() (+22 more)

### Community 24 - "Exam Persistence Queries"
Cohesion: 0.10
Nodes (32): find_recent_duplicate(), get_exam(), list_exams(), PredictResponse, _count(), _create(), _minutes_ago(), test_absent_patient_code_is_generated_and_persisted() (+24 more)

### Community 25 - "Encrypted Room Database"
Cohesion: 0.14
Nodes (3): PendingUploadDao, PendingUploadEntity, UploadScheduler

### Community 26 - "Analyzer Catalog"
Cohesion: 0.07
Nodes (26): Analyzer, colour_cue(), get_analyzer(), is_real_model_available(), MockAnalyzer, model_path(), OnnxAnalyzer, _softmax() (+18 more)

### Community 27 - "Duplicate Retry Tests"
Cohesion: 0.11
Nodes (15): engine_calls(), post(), test_a_different_patient_is_a_new_exam(), test_a_key_takes_precedence_over_the_fingerprint(), test_blank_patient_id_retry_keeps_the_generated_code(), test_blank_patient_id_retry_replays_the_same_exam(), test_blank_patient_id_retry_with_no_eye_also_replays(), test_blank_patient_id_still_separates_the_two_eyes() (+7 more)

### Community 28 - "ResultHero.kt"
Cohesion: 0.06
Nodes (10): drawEyeLayers(), drawLayer(), ease(), explodeAt(), EyeLayer, glowAt(), labelAlphaAt(), retinaEdgeAt() (+2 more)

### Community 29 - "ExerciseType"
Cohesion: 0.29
Nodes (5): ExerciseType, BlinkPalm, FocusShift, FollowDot, ExerciseMenuItem

### Community 30 - "Audit Regression Tests"
Cohesion: 0.10
Nodes (18): _assert_uzbek_detail(), _boom(), _LoadedEngine, test_a_correct_key_still_works(), test_a_correct_non_ascii_key_is_accepted(), test_a_normal_upload_is_unaffected(), test_declared_oversize_is_413(), test_exams_list_carries_model_version() (+10 more)

### Community 32 - "test_prepare_external_eye_kaggle.py"
Cohesion: 0.33
Nodes (13): _img(), _labels(), prep(), _run(), test_csv_rows_point_at_renamed_copies(), test_exact_duplicates_and_cross_class_conflicts(), test_images_below_min_side_are_excluded(), test_label_map_is_fixed() (+5 more)

### Community 33 - "test_claude_engine.py"
Cohesion: 0.07
Nodes (81): fewshot_input_tokens(), load_fewshot_examples(), FakeAnthropic, assert_clean(), assert_lossless_copy(), _bad_edema_case(), _bad_enum_case(), _bad_issue_case() (+73 more)

### Community 34 - "Integration Auth Tests"
Cohesion: 0.13
Nodes (10): keyed_client(), test_a_configured_key_logs_no_such_warning(), test_a_second_client_without_default_headers_is_anonymous(), test_api_paths_are_all_guarded(), test_auth_rejection_never_reaches_the_database(), test_comparison_is_constant_time(), test_every_open_path_answers_without_a_key(), test_only_the_api_router_carries_the_dependency() (+2 more)

### Community 36 - "test_logging.py"
Cohesion: 0.08
Nodes (41): purge_app_modules(), test_postgres_engine_hides_bound_values(), test_sql_errors_do_not_carry_bound_values(), _build_app(), _cleanup_app(), _is_app_line(), _named_handlers(), _probe_code() (+33 more)

### Community 38 - "Error Envelope Tests"
Cohesion: 0.16
Nodes (12): assert_envelope(), test_bad_eye_value_is_422(), test_empty_upload_is_invalid_image(), test_engine_failure_is_500_inference_error(), test_method_not_allowed_still_uses_the_envelope(), test_missing_file_part_is_a_string_detail_422(), test_no_error_response_ever_has_a_list_detail(), test_oversized_upload_is_413() (+4 more)

### Community 39 - "Rate Limit Tests"
Cohesion: 0.12
Nodes (16): _header(), RateLimitMiddleware, _assert_uzbek_429(), _scope(), test_429_still_carries_cors_headers(), test_a_different_client_ip_has_its_own_quota(), inner(), test_a_path_outside_the_prefix_is_never_limited() (+8 more)

### Community 41 - "run_claude_eval.py"
Cohesion: 0.10
Nodes (15): _at_least(), _ci(), _held_out(), LabelRow, list_images(), _markdown(), pass_bar(), patients_across_splits() (+7 more)

### Community 42 - "analyze.py"
Cohesion: 0.08
Nodes (14): AnalysisTypeOut, AnalyzeResponse, FindingOut, analyze(), _assess_external_eye(), _find_duplicate(), _findings(), list_analyses() (+6 more)

### Community 43 - "Contract Auth Tests"
Cohesion: 0.18
Nodes (11): anonymous(), test_correct_key_is_accepted(), test_exams_list_is_guarded_too(), test_head_root_answers_with_a_wrong_key(), test_head_root_answers_without_a_key(), test_health_is_open(), test_key_prefix_is_not_enough(), test_missing_key_is_401() (+3 more)

### Community 44 - "Predict Contract Tests"
Cohesion: 0.16
Nodes (15): body(), test_all_fifteen_legacy_keys_present(), test_body_validates_against_the_frozen_schema(), test_decision_and_quality_are_in_the_frozen_enums(), test_disclaimer_is_the_frozen_string(), test_exactly_seventeen_keys_and_nothing_invented(), test_eye_is_optional_and_echoed_as_null(), test_field_types() (+7 more)

### Community 45 - "base.py"
Cohesion: 0.07
Nodes (11): report(), ReportIn, _build(), _connect_args(), dispose_engine(), get_engine(), get_session(), get_session_factory() (+3 more)

### Community 46 - "tests/conftest.py"
Cohesion: 0.18
Nodes (9): authed_client(), blurry_jpeg_bytes(), _build_app(), client(), dark_jpeg_bytes(), norefer_jpeg_bytes(), _purge_app_modules(), refer_jpeg_bytes() (+1 more)

### Community 47 - "Focus Shift Exercise"
Cohesion: 0.16
Nodes (8): Completed, FocusPhase, Far, Near, FocusShiftUiState, FocusShiftViewModel, Idle, Running

### Community 48 - "Eye Symmetry Analysis"
Cohesion: 0.32
Nodes (3): EyeSymmetryAnalyzer, EyeSymmetrySample, EyeSymmetryAnalyzerTest

### Community 49 - "ScreeningHistoryDatabase"
Cohesion: 0.13
Nodes (5): Android app (composeApp/), Commands (run from repo root), local.properties (repo root, git-ignored, never commit), Things that bite, ScreeningHistoryDatabase

### Community 50 - "Error Envelope Core"
Cohesion: 0.18
Nodes (9): _detail_for(), _envelope(), _name_for(), register_handlers(), _api_error(), _http(), _unhandled(), _validation() (+1 more)

### Community 51 - "Synthetic Test Images"
Cohesion: 0.20
Nodes (8): main(), blurry_jpeg(), calibrated_jpeg(), dark_jpeg(), encode_jpeg(), norefer_jpeg(), not_an_image(), refer_jpeg()

### Community 52 - "test_structured_logging.py"
Cohesion: 0.12
Nodes (28): _client_headers(), configured(), _events(), _external_eye_payload(), _fundus_failures(), _lines(), test_a_cancelled_call_is_its_own_outcome(), test_a_cancelled_fundus_call_still_writes_its_claude_call() (+20 more)

### Community 54 - "Superpowers Design Docs"
Cohesion: 0.14
Nodes (16): Release API URL Implementation Plan, checkReleaseSecrets Gradle guard task, RELEASE_API_URL local.properties setting, Security and PHI hardening implementation plan, Clean Architecture refactor design spec, Hilt NetworkModule, ScreeningRepository interface and ScreeningRepositoryImpl, ScreeningResult domain model and Decision enum (+8 more)

### Community 55 - "Follow-Dot Exercise"
Cohesion: 0.16
Nodes (6): runPhase(), Completed, FollowDotUiState, FollowDotViewModel, Idle, Running

### Community 56 - "run_external_eye_eval.py"
Cohesion: 0.11
Nodes (21): _ci(), classify_assessment(), display_code(), estimate_input_tokens(), _fmt_num(), ImageResult, _is_predicted_abnormal(), main() (+13 more)

### Community 57 - "DB Failure Contract Tests"
Cohesion: 0.26
Nodes (7): _explode(), test_a_retry_after_a_recovered_database_succeeds(), test_authenticated_mode_behaves_identically(), test_failure_detail_never_leaks_the_database_error(), test_no_verdict_is_returned_alongside_the_failure(), test_ungradable_persistence_failure_also_fails_the_request(), test_write_failure_is_500_persistence_error()

### Community 58 - "test_model_unavailable.py"
Cohesion: 0.17
Nodes (7): shadow_client(), test_demo_mode_readiness_is_200(), test_health_reports_the_model_as_not_loaded(), test_liveness_and_ping_still_answer(), test_no_mock_prediction_is_ever_served(), test_predict_is_503_model_unavailable(), test_readiness_is_503_without_a_verified_artifact()

### Community 59 - "Static Serving Integration"
Cohesion: 0.22
Nodes (9): created(), storage_root(), test_a_rejected_upload_leaves_no_file_behind(), test_an_ungradable_exam_writes_the_original_but_no_heatmap(), test_no_heatmap_file_is_written(), test_original_bytes_are_on_disk_unmodified(), test_png_upload_is_stored_with_a_png_extension(), test_served_bytes_equal_the_bytes_on_disk() (+1 more)

### Community 60 - "PomodoroViewModel.kt"
Cohesion: 0.17
Nodes (5): PomodoroPhase, BREAK, FOCUS, PomodoroState, PomodoroViewModel

### Community 61 - "Frozen interface kit (schemas, engine Protocol, CRUD signatures)"
Cohesion: 0.25
Nodes (7): Backend Spec v4 (Parallel Worktree Execution Plan), Agent B: db (models, base, crud bodies), CRUD frozen signatures (create_exam_with_result, find_recent_duplicate), DB schema (patients, exams, results, audit_log), decide() decision logic (REFER/NO_REFER/UNGRADABLE), Frozen interface kit (schemas, engine Protocol, CRUD signatures), Pilot-phase deferred items (C7: RLS, consent, outbox, MinIO)

### Community 63 - "Predict Step Failure Tests"
Cohesion: 0.19
Nodes (16): upload(), test_blank_patient_id_is_treated_as_missing(), test_generated_code_is_persisted_not_just_returned(), test_generated_codes_are_distinct_per_exam(), test_missing_patient_id_gets_a_server_code(), test_provided_patient_id_is_echoed_verbatim(), _explode(), _explode_disk() (+8 more)

### Community 64 - "test_admin_key.py"
Cohesion: 0.15
Nodes (25): admin_warnings(), assert_forbidden(), _clean_env(), make_exam(), open_app(), _open(), paths(), secured() (+17 more)

### Community 66 - "Blink & Palm Exercise"
Cohesion: 0.23
Nodes (6): BlinkingRunning, BlinkPalmUiState, BlinkPalmViewModel, Completed, Idle, PalmingRunning

### Community 67 - "models.py"
Cohesion: 0.07
Nodes (22): _lookup_replay(), create_exam_with_result(), _create_patient_with_generated_code(), find_by_idempotency_key(), generate_patient_code(), get_or_create_patient(), _newest_exam_within(), _select_by_patient_code() (+14 more)

### Community 68 - "Screen Routes"
Cohesion: 0.12
Nodes (16): Screen, About, AnalysisCapture, AnalysisResult, AnalysisTypes, BlinkPalm, Camera, EyeCareMenu (+8 more)

### Community 70 - "Admin Dashboard"
Cohesion: 0.24
Nodes (5): _absolute(), fetch_exam(), fetch_exams(), _headers(), _table_row()

### Community 72 - "make_assessment"
Cohesion: 0.16
Nodes (29): make_assessment(), assert_ungradable(), run(), test_graded_results_are_good_quality_and_ungradable_are_poor(), test_rule1_gate_failure_equals_the_frozen_decide(), test_rule1_gate_failure_text_is_the_generic_one(), test_rule1_no_assessment_equals_the_frozen_decide(), test_rule2_non_fundus_is_ungradable_with_the_fundus_text() (+21 more)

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
Cohesion: 0.14
Nodes (7): post_predict(), _post(), _explode(), test_a_read_failure_does_not_masquerade_as_persistence_error(), test_failed_write_leaves_no_exam_in_the_history(), test_media_written_before_a_failed_write_is_not_advertised(), test_retry_after_recovery_yields_exactly_one_row()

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
Cohesion: 0.11
Nodes (8): bind(), _clean(), _error_code(), _header(), JsonLineFormatter, put(), scrub(), _where()

### Community 88 - "test_analyze.py"
Cohesion: 0.20
Nodes (17): _photo(), _post(), shadow_client(), test_analyze_requires_api_key(), test_blurry_photo_is_ungradable(), test_dr_predict_contract_is_untouched(), test_duplicate_upload_replays_instead_of_creating(), test_every_type_returns_a_full_result() (+9 more)

### Community 89 - "test_error_detail_is_string.py"
Cohesion: 0.35
Nodes (6): error_responses(), _explode(), test_every_error_path_returns_a_non_empty_string_detail(), test_inference_error_detail_is_a_string(), test_persistence_error_detail_is_a_string(), test_unauthorized_detail_is_a_string()

### Community 90 - "Stream Cap Regression"
Cohesion: 0.17
Nodes (9): MaxBodySizeMiddleware, test_raw_stream_cap_aborts_a_chunked_body(), never_called(), receive(), send(), test_raw_stream_cap_lets_a_small_body_through(), inner(), receive() (+1 more)

### Community 91 - "POST /predict flow (11 steps)"
Cohesion: 0.22
Nodes (5): Agent A: inference (preprocess, quality, torch_engine, gradcam), InferenceEngine Protocol and get_engine factory, MockEngine (intensity-band deterministic), POST /predict flow (11 steps), Quality gate before verdict

### Community 92 - "Model & Asset READMEs"
Cohesion: 0.25
Nodes (7): PredictResponse schema (15 legacy keys + request_id, mode), Android README (EYE DETECT AI app), Android stack (Compose, CameraX, Retrofit/OkHttp, Coil), Eye exercises, 20-20-20 reminder, Pomodoro, Result sharing via Intent.ACTION_SEND, 3-screen flow (Patient, Camera, Result), Traffic-light result with confidence and Grad-CAM heatmap

### Community 93 - "test_analyze.py"
Cohesion: 0.22
Nodes (18): _analyzer(), _external_eye_type(), FakeClaudeClient, _payload(), _response(), test_app_lifespan_closes_claude_http_clients(), test_assess_accepts_a_top_finding_tied_with_another_code(), test_assess_accepts_all_classes_and_a_valid_gradable_result() (+10 more)

### Community 94 - "Android PLAN.md (Keyingi ishlar rejasi)"
Cohesion: 0.18
Nodes (11): Android client evidence appendix (file:line cites at f6e4a0c), Android PLAN.md (Keyingi ishlar rejasi), Compose back-stack navigation with rememberSaveable, friendly()/httpErrorMapping showing detail, Network reliability (HTTP error mapping, retry, cancel, progress, health), Offline history (Room) and symmetry comparison, Release readiness (R8 minify, icon, build types, semver), Retry resends retained file (vm.retry) (+3 more)

### Community 96 - "AnalysisViewModel"
Cohesion: 0.13
Nodes (6): AnalysisUiState, AnalysisViewModel, Error, Idle, Loading, Success

### Community 97 - "test_claude_http.py"
Cohesion: 0.12
Nodes (13): ClaudeAPIError, _error_from(), call(), make_client(), test_key_is_not_in_the_client_repr(), test_no_anthropic_sdk_import_in_app_or_eval(), test_no_automatic_retry(), test_non_2xx_raises_with_status_and_error_type() (+5 more)

### Community 98 - "test_claude_wiring.py"
Cohesion: 0.17
Nodes (15): claude_app(), ClaudeApp, result_rows(), test_dark_image_makes_no_claude_call(), test_dedup_replay_makes_exactly_one_claude_call(), test_engine_failure_is_500_inference_error_and_nothing_is_stored(), test_graded_no_refer(), test_graded_refer_persists_the_assessment_and_the_model_version() (+7 more)

### Community 99 - "Prompts for Claude Code — Claude engine migration"
Cohesion: 0.11
Nodes (17): 1a. Tests (Sonnet / Haiku), 1b. Implementation (Opus), 1c. Review (reviewer model), 2a. Tests (Sonnet), 2b. Implementation (Opus), 2c. Review (reviewer model), 3a. Tests (Sonnet), 3b. Implementation (Opus) (+9 more)

### Community 101 - "EYE DETECT AI — Android integration guide"
Cohesion: 0.15
Nodes (13): 10. Trying it out, 11. More, 1. Quick start, 2.1 Correlation headers (optional, recommended), 2. Authentication, 3. Endpoints the app uses, 5.1 Decision → UI, 5. Response: `PredictResponse` (+5 more)

### Community 102 - "MainActivity.kt"
Cohesion: 0.08
Nodes (17): ExerciseStats, isToday(), ReminderSettings, AppRoot(), AboutCard(), AboutScreen(), ExerciseCompletionCard(), PrimaryButton() (+9 more)

### Community 105 - "Settings"
Cohesion: 0.05
Nodes (36): Settings, decide(), decide_from_assessment(), DecisionResult, _rule_grade(), _ungradable(), 3.10 Requirements (Phase 1), 3.11 Vercel files (Phase 3) (+28 more)

### Community 115 - "Backend verify & run (backend/)"
Cohesion: 0.29
Nodes (6): Backend verify & run (backend/), Docker parity (CI job 3), Non-negotiables (from CLAUDE.md §7), One-time environment (Python 3.11), Run locally, The gate (same order as .github/workflows/backend-ci.yml)

### Community 116 - "Models: train → evaluate → ship"
Cohesion: 0.40
Nodes (4): Hard rules, Models: train → evaluate → ship, Pipelines, Serving a real model

### Community 117 - "CLAUDE.md — EYE DETECT AI"
Cohesion: 0.40
Nodes (4): CLAUDE.md — EYE DETECT AI, graphify, Project skills (`.claude/skills/`), pstack (vendored skill pack, `.claude/PSTACK.md`)

### Community 118 - "train_external_eye.py"
Cohesion: 0.08
Nodes (13): Fundus, main(), metrics(), normalise(), predict(), seed_all(), ExternalEyeDataset, load_images() (+5 more)

### Community 119 - "Camera and quality control (FrameQualityAnalyzer)"
Cohesion: 0.50
Nodes (3): Camera and quality control (FrameQualityAnalyzer), BitmapLoader.compressForUpload, PupilHeuristics with MediaPipe IrisLandmarker

### Community 120 - "Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)"
Cohesion: 0.06
Nodes (30): backend CLAUDE.md (agent rules), Two input domains reach engine.predict (RGB HWC vs normalised CHW), docker-compose.yml (api, admin, postgres services), compose admin service (streamlit), compose api service, compose postgres service (prod profile), backend README.md, DERETFound_DR_APTOS2019 staged checkpoint (unvalidated) (+22 more)

### Community 121 - "main"
Cohesion: 0.13
Nodes (13): ClaudeHTTPClient, evaluate(), bounded(), screen(), ImageResult, Item, _local_checks(), main() (+5 more)

### Community 122 - "test_predict_async.py"
Cohesion: 0.20
Nodes (11): _submit(), test_a_failing_dedup_lookup_is_500_inference_error(), test_a_resent_payload_replays_the_stored_exam(), test_async_flow_returns_the_same_wire_shape_as_sync(), test_bad_input_is_rejected_synchronously(), test_engine_failure_is_an_immediate_500_and_nothing_is_stored(), test_importing_the_app_does_not_import_celery(), test_invalid_eye_is_rejected_synchronously() (+3 more)

### Community 124 - "Migration notes"
Cohesion: 0.10
Nodes (17): ClaudeExternalEyeOutputError, 2026-11-21 — Phase 0, at `d339fc5` (kit commit on `main` @ `212f773`), 2026-11-22 — local run with the real key (closes Phase 2's manual check), Baseline, Edit map, Eval results, External-eye evaluation, first real run (2026-12-08), External-eye probability-sum fix (2026-12-09) (+9 more)

### Community 125 - "analysis_crud.py"
Cohesion: 0.20
Nodes (17): _build_synthetic_tree(), _make_jpeg(), prep(), test_average_hash_identical_and_near_duplicate(), test_detect_near_duplicates_reports_reencoded_pair(), test_docstring_notes_no_patient_id(), test_extract_zip_safe_rejects_path_traversal(), test_find_class_root_direct_and_nested() (+9 more)

### Community 126 - "claude_analyzer.py"
Cohesion: 0.18
Nodes (6): _decodes_to(), _is_upright(), _kept_app(), prepare_jpeg(), _strip_metadata(), estimate_input_tokens()

### Community 128 - "prepare_external_eye_kaggle.py"
Cohesion: 0.20
Nodes (9): Candidate, clean(), label_for(), main(), sample(), scan(), write_outputs(), average_hash() (+1 more)

### Community 129 - "Migration plan — Claude vision engine + Vercel deployment"
Cohesion: 0.13
Nodes (14): get_engine(), UnavailableEngine, 0. Goal and scope, 10. For the Android developer (not backend work), 1. Current state (audited), 2. Issues to fix during the migration, 4. Tests that legitimately change, 5. New tests (+6 more)

### Community 130 - "smoke_claude.sh"
Cohesion: 0.42
Nodes (9): expect(), fail(), find_image(), green(), pass(), post(), red(), smoke_claude.sh script (+1 more)

### Community 135 - "External-eye evaluation"
Cohesion: 0.33
Nodes (5): Data, External-eye evaluation, How to run, Results (2026-12-08), What runs

### Community 136 - "PredictResponse"
Cohesion: 0.20
Nodes (5): PredictResponse, TaskResponse, TaskStatusResponse, ApiService, SequencedFakeApiService

### Community 137 - "fundus_v2.md"
Cohesion: 0.25
Nodes (7): Reference examples, Step 1 — What kind of image is this? (`image_type`), Step 2 — Can it be graded? (`gradable`, `quality_issues`), Step 3 — Lesion checklist (`lesions`), Step 4 — ICDR grade (`icdr_grade`), Step 5 — `referable_probability`, Step 6 — `rationale`

### Community 138 - "External-eye clinical model — dataset specification"
Cohesion: 0.25
Nodes (7): Consent and ethics, Expert review, External-eye clinical model — dataset specification, Image requirements, Manifest, Minimum validation gate, Required classes

### Community 139 - "fundus_v1.md"
Cohesion: 0.29
Nodes (6): Step 1 — What kind of image is this? (`image_type`), Step 2 — Can it be graded? (`gradable`, `quality_issues`), Step 3 — Lesion checklist (`lesions`), Step 4 — ICDR grade (`icdr_grade`), Step 5 — `referable_probability`, Step 6 — `rationale`

### Community 140 - "Prompt v1 vs v2: decision rule"
Cohesion: 0.25
Nodes (7): After the decision, Counting (strict), Decision, in order, Prompt v1 vs v2: decision rule, The run, What the report must show, Why a rule first

### Community 141 - "train_skin.py"
Cohesion: 0.15
Nodes (14): CleanResult, detect_near_duplicates(), extract_zip_safe(), find_class_root(), ImageRecord, is_augmented_name(), main(), _parse_args() (+6 more)

### Community 142 - "Prompt v1 vs v2: decision under the approved rule (2026-12-08)"
Cohesion: 0.25
Nodes (7): How sure this is, Next steps (the rule's "After the decision"), Paired comparison, per class, Per prompt (strict counting), Prompt v1 vs v2: decision under the approved rule (2026-12-08), Same images, same path, The rule, step by step

### Community 143 - "test_latency.py"
Cohesion: 0.27
Nodes (8): _percentile(), _predict(), test_four_concurrent_predicts_each_finish_under_25s(), one(), test_mock_predict_p95_under_300ms(), test_the_semaphore_is_released_under_concurrency(), one(), test_ungradable_path_is_not_slower_than_the_graded_one()

### Community 145 - "external_eye_probs"
Cohesion: 0.19
Nodes (8): external_eye_probs(), evaluate(), bounded(), screen(), LabelRow, _read_and_check_local(), _read_capped_file(), read_labels()

### Community 146 - "db"
Cohesion: 0.25
Nodes (7): Abnormal vs normal (in-catalogue only), Claude external-eye eval — 2026-12-08, claude-sonnet-5-5, external-eye-prompt-v1, Confusion matrix (rows = true code, columns = outcome), Limitations, Out-of-catalogue predictions (`Uveitis` -> `out_of_catalogue`), Strict per-class metrics (in-catalogue only), Ungradable rate, latency, tokens, and cost

### Community 147 - "test_log_privacy.py"
Cohesion: 0.21
Nodes (6): _explode(), _rendered(), test_dedup_failure_log_has_no_photo_hash(), test_rate_limit_new_bucket_log_has_no_ip(), inner(), send()

### Community 148 - "Eye Detect AI — Claude Code migration kit"
Cohesion: 0.40
Nodes (4): Before you show results to anyone, Eye Detect AI — Claude Code migration kit, How to use it, What is inside

### Community 149 - "Agent C: api (main, predict, exams, security, storage)"
Cohesion: 0.40
Nodes (5): Agent C: api (main, predict, exams, security, storage), Health endpoints (/health, /live, /ready), X-API-Key authInterceptor, ApiClient.ping() HEAD health check, Backend config via local.properties (API_KEY, API_BASE_URL)

### Community 150 - "functions"
Cohesion: 0.50
Nodes (3): maxDuration, functions, app/main.py

### Community 153 - "ClaudeExternalEyeAnalyzer"
Cohesion: 0.26
Nodes (5): ClaudeExternalEyeAnalyzer, _close_schema(), external_eye_json_schema(), External-eye evaluation harness (2026-12-08, not yet run on real API), test_external_eye_claude_schema_has_all_supported_classes()

### Community 155 - "build_client"
Cohesion: 0.26
Nodes (5): build_client(), cyrillic_key_client(), shadow_client(), small_cap_client(), test_shadow_never_replays_a_stored_mock_exam()

### Community 157 - "PredictPolling"
Cohesion: 0.40
Nodes (3): configureApi(), PredictPolling, ApiServiceTest

### Community 158 - "predictAndAwait"
Cohesion: 0.23
Nodes (4): ApiService, predictAndAwait(), PredictFailedException, PredictTimeoutException

### Community 159 - "ClaudeEngine"
Cohesion: 0.20
Nodes (3): ClaudeEngine, ClaudeOutputError, ClaudePrediction

### Community 162 - "AnalysisApi"
Cohesion: 0.22
Nodes (3): NoOpAnalysisApi, AnalysisApi, KtorAnalysisApi

### Community 163 - "fetch_skin.py"
Cohesion: 0.16
Nodes (8): main(), _pixel_hash(), main(), download(), get_json(), main(), search(), main()

### Community 164 - "AnalyzeResponse"
Cohesion: 0.36
Nodes (3): AnalysisFinding, AnalysisTypeInfo, AnalyzeResponse

## Knowledge Gaps
- **57 isolated node(s):** `Idle`, `Loading`, `Error`, `Home`, `Patient` (+52 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1024 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `upload()` connect `Predict Step Failure Tests` to `test_log_privacy.py`, `Duplicate Retry Tests`, `build_client`, `Audit Regression Tests`, `Integration Auth Tests`, `test_logging.py`, `Error Envelope Tests`, `Contract Auth Tests`, `Predict Contract Tests`, `test_structured_logging.py`, `DB Failure Contract Tests`, `test_model_unavailable.py`, `Static Serving Integration`, `test_admin_key.py`, `Static Serving Contract`, `Ungradable Wire Tests`, `DB Failure Integration`, `Engine Spy Safety Test`, `test_storage_switch.py`, `test_analyze.py`, `test_error_detail_is_string.py`, `test_claude_wiring.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **What connects `Idle`, `Loading`, `Error` to the rest of the system?**
  _57 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `EyeCareComponents.kt` be split into smaller, more focused modules?**
  _Cohesion score 0.10227272727272728 - nodes in this community are weakly interconnected._
- **Why does `QualityLevel` connect `EyeComponents.kt` to `QualityLevel`, `Camera & Language UI`, `PupilHeuristics`, `ScreeningViewModelTest.kt`, `QualityLevel`, `ResultScreen.kt`, `Eye Symmetry Analysis`, `History Screen UI`, `ScreeningViewModel.kt`, `PupilHeuristicsTest`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Should `ApiClient.kt` be split into smaller, more focused modules?**
  _Cohesion score 0.12857142857142856 - nodes in this community are weakly interconnected._
- **Why does `get_settings()` connect `get_settings` to `_shim.py`, `exams.py`, `predict.py`, `test_latency.py`, `_appkit.py`, `test_log_privacy.py`, `Exam Persistence Queries`, `Analyzer Catalog`, `Duplicate Retry Tests`, `fetch_skin.py`, `test_logging.py`, `Error Envelope Tests`, `analyze.py`, `base.py`, `tests/conftest.py`, `test_structured_logging.py`, `Static Serving Integration`, `models.py`, `test_error_detail_is_string.py`, `test_claude_wiring.py`, `Settings`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Should `Image Preprocessing` be split into smaller, more focused modules?**
  _Cohesion score 0.06804214223002635 - nodes in this community are weakly interconnected._