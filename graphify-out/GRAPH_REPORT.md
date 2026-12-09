# Graph Report - wt-orphans-2  (2026-12-09)

## Corpus Check
- 239 files · ~186,357 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 34 file(s) not represented in the graph (top: .xml 13, (none) 9, .properties 3)

## Summary
- 3618 nodes · 9368 edges · 174 communities (125 shown, 49 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 441 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3e13bb9b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- EyeCareComponents.kt
- ApiClient.kt
- Image Preprocessing
- EyeComponents.kt
- main
- Camera & Language UI
- ModuleType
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
- upload
- ScreeningViewModel.kt
- claude_engine.py
- get_settings
- Exam Persistence Queries
- Encrypted Room Database
- get_settings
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
- main
- Contract Auth Tests
- Predict Contract Tests
- base.py
- tests/conftest.py
- Focus Shift Exercise
- Eye Symmetry Analysis
- ScreeningHistoryDatabase
- observability.py
- buildconfig
- test_structured_logging.py
- IrisLandmarker.kt
- Superpowers Design Docs
- Follow-Dot Exercise
- run_external_eye_eval.py
- DB Failure Contract Tests
- test_model_unavailable.py
- Static Serving Integration
- PomodoroViewModel.kt
- Migration plan — Claude vision engine + Vercel deployment
- PomodoroWorkerTest.kt
- Predict Step Failure Tests
- test_admin_key.py
- Database Key Provider
- Blink & Palm Exercise
- crud.py
- Screen Routes
- QualityLevel
- Admin Dashboard
- ScreeningViewModelTest.kt
- make_assessment
- Screening History DAO
- analyzer.py
- Smoke Test Script
- Static Serving Contract
- Ungradable Wire Tests
- DB Failure Integration
- collections_abc
- errors.py
- Engine Spy Safety Test
- analysis_crud.py
- Clean Code Principles
- Eye Side Labels
- models.py
- test_storage_switch.py
- ClaudeAPIError
- test_analyze.py
- test_error_detail_is_string.py
- Stream Cap Regression
- POST /predict flow (11 steps)
- Model & Asset READMEs
- test_analyze.py
- Android PLAN.md (Keyingi ishlar rejasi)
- test_failed_uploads.py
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
- docker-compose.yml (api, admin, postgres services)
- test_predict_async.py
- UploadScheduler.kt
- Migration notes
- analysis_crud.py
- AnalysisApi.kt
- ReminderSettingsViewModel
- prepare_external_eye_kaggle.py
- fake
- smoke_claude.sh
- synthetic.py
- _shim.py
- EyeCareApp.kt
- PupilHeuristics
- build_client
- _install_in_memory_crud
- fundus_v2.md
- External-eye clinical model — dataset specification
- fundus_v1.md
- Prompt v1 vs v2: decision rule
- train_skin.py
- Prompt v1 vs v2: decision under the approved rule (2026-12-08)
- test_latency.py
- _FakeSession
- prepare_dr.py
- db
- _build_preprocess
- Eye Detect AI — Claude Code migration kit
- _wire
- functions
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- Claude DR eval — 2026-11-22, claude-sonnet-5-5, prompt v2
- ClaudeExternalEyeAnalyzer
- Claude DR eval — 2026-12-08, claude-sonnet-5-5, prompt v1
- test_claude_call_line_fields_and_no_secrets
- store_listing_visual_philosophy.md
- predictAndAwait
- test_importing_the_app_does_not_import_celery
- NotificationHelper
- fewshot_input_tokens
- Android client (ApiClient, ScreeningViewModel)
- fetch_skin.py
- UploadScheduler
- test_onnx_analyzer.py
- db
- HistoryDaysTest.kt
- limits.py
- decide() decision logic (threshold on server)
- post_predict
- test_concurrent_get_or_create_patient_leaves_exactly_one_row
- jfif_with_thumbnail

## God Nodes (most connected - your core abstractions)
1. `upload()` - 124 edges
2. `FakeAnthropic` - 79 edges
3. `make_assessment()` - 68 edges
4. `get_settings()` - 66 edges
5. `ClaudeApp` - 50 edges
6. `Settings` - 42 edges
7. `EyeCarePreferencesRepository` - 42 edges
8. `run_screening()` - 40 edges
9. `ScreeningViewModelTest` - 39 edges
10. `build_client()` - 36 edges

## Surprising Connections (you probably didn't know these)
- `Things that bite` --references--> `ScreeningHistoryDatabase`  [INFERRED]
  .claude/skills/android-build/SKILL.md → composeApp/src/androidMain/kotlin/com/eyedetect/ai/data/history/ScreeningHistoryDatabase.kt
- `3.7 `/predict/async` on Vercel (Phase 3)` --references--> `run_screening()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/api/predict.py
- `How to run` --references--> `prepare_jpeg()`  [INFERRED]
  backend/docs/EXTERNAL_EYE_EVAL.md → backend/app/inference/claude_engine.py
- `3.1 Request flow (`POST /api/v1/predict`, step numbers as in `predict.py`)` --references--> `decide_from_assessment()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/inference/decision.py
- `3.5 Decision (`decide_from_assessment()` in `app/inference/decision.py`, additive)` --references--> `decide_from_assessment()`  [INFERRED]
  backend/docs/MIGRATION_PLAN.md → backend/app/inference/decision.py

## Import Cycles
- None detected.

## Communities (174 total, 49 thin omitted)

### Community 0 - "EyeCareComponents.kt"
Cohesion: 0.10
Nodes (16): DotTrackerCanvas(), ExerciseCompletionCard(), GameCard(), IntervalChipRow(), MenuCard(), TimerRing(), InfoBanner(), PrimaryButton() (+8 more)

### Community 2 - "ApiClient.kt"
Cohesion: 0.10
Nodes (3): AiReport, ApiClient, KtorApiService

### Community 3 - "Image Preprocessing"
Cohesion: 0.07
Nodes (32): _to_tensor(), _as_rgb_uint8(), display_copy(), load_rgb(), retina_crop(), to_model_input(), render(), _framed() (+24 more)

### Community 4 - "EyeComponents.kt"
Cohesion: 0.08
Nodes (41): EyeSymmetryUiState, AnalysisResultScreen(), DisclaimerText(), ErrorState(), EyeSelector(), EyeSymmetryCard(), formatProbabilityPercent(), HeatCell() (+33 more)

### Community 5 - "main"
Cohesion: 0.15
Nodes (7): Lesions, load_images(), main(), metrics(), normalise(), predict(), seed_all()

### Community 6 - "Camera & Language UI"
Cohesion: 0.06
Nodes (7): CameraScreen(), OnImageSavedCallback, CaptureReviewSheet(), fileLabel(), FlashModeChip(), GalleryPickSheet(), WarningBanner()

### Community 7 - "ModuleType"
Cohesion: 0.16
Nodes (5): _build_crud(), _build_quality(), assess(), _StubFinder, _StubLoader

### Community 8 - "EyeDetectTheme"
Cohesion: 0.12
Nodes (3): EyeDetectTheme(), MainFlowTest, ResultScreenTest

### Community 9 - "Config & Mode Enforcement"
Cohesion: 0.10
Nodes (23): decide(), grade_for_mean(), mean_gray(), MockEngine, decode_rgb(), blur_var(), test_all_fifteen_legacy_keys_present(), test_blurry_and_dark_fixtures_fail_their_gates() (+15 more)

### Community 11 - "Image Quality Gate"
Cohesion: 0.11
Nodes (22): _as_rgb_uint8(), assess(), blur_variance(), mean_gray(), QualityReport, QualitySettings, _decode(), StubSettings (+14 more)

### Community 12 - "exams.py"
Cohesion: 0.10
Nodes (14): fill_additive_keys(), _detail(), get_exam(), _list(), list_exams(), require_admin_key(), ApiError, verify_api_key() (+6 more)

### Community 13 - "predict.py"
Cohesion: 0.08
Nodes (24): get_predict_status(), _load(), _lookup_replay(), _persist(), predict(), predict_async(), _read_capped(), run_screening() (+16 more)

### Community 14 - "pytest"
Cohesion: 0.12
Nodes (43): _bad_edema_case(), _bad_enum_case(), _bad_issue_case(), _bad_presence_case(), jpeg_bytes(), make_engine(), make_settings(), png_bytes() (+35 more)

### Community 15 - "test_claude_eval.py"
Cohesion: 0.07
Nodes (84): _ClosableFake, ev(), fake(), FakeEngine, fundus_item(), good_summary(), _jpeg(), make_dataset() (+76 more)

### Community 17 - "ScreeningHistoryEntity"
Cohesion: 0.12
Nodes (4): ScreeningHistoryEntity, ScreeningHistoryRepository, ScreeningHistoryStore, HistoryViewModel

### Community 18 - "AnalysisScreens.kt"
Cohesion: 0.08
Nodes (15): AnalysisCaptureScreen(), AnalysisResultContent(), AnalysisTypeScreen(), DetailRow(), FindingRow(), newCaptureUri(), qualityLabel(), riskColor() (+7 more)

### Community 19 - "History Screen UI"
Cohesion: 0.09
Nodes (9): DayStrip(), HistoryEntryCard(), HistoryScreen(), HistoryStatsRow(), lastDays(), localizedQuality(), PendingUploadCard(), startOfDay() (+1 more)

### Community 20 - "upload"
Cohesion: 0.10
Nodes (34): ExternalEyeAssessment, ExternalEyeFinding, _fundus_failures(), message_response(), _analyzer_with(), ev(), _jpeg_with_exif_comment(), make_external_eye_assessment() (+26 more)

### Community 21 - "ScreeningViewModel.kt"
Cohesion: 0.08
Nodes (12): friendlyErrorMessage(), httpErrorMessage(), Error, FromFile, FromGalleryUri, Idle, Loading, Queued (+4 more)

### Community 22 - "claude_engine.py"
Cohesion: 0.07
Nodes (14): FundusAssessment, Lesions, assessment_json_schema(), ClaudeEngine, ClaudeOutputError, _close_schema(), _decodes_to(), _image_block() (+6 more)

### Community 23 - "get_settings"
Cohesion: 0.06
Nodes (28): engine_for(), require_api_key(), get_settings(), JsonLineFormatter, auth_disabled(), warn_if_no_admin_key(), warn_if_unprotected(), _claude_ok() (+20 more)

### Community 24 - "Exam Persistence Queries"
Cohesion: 0.10
Nodes (28): find_by_idempotency_key(), find_recent_duplicate(), get_exam(), list_exams(), _count(), _create(), _minutes_ago(), test_absent_patient_code_is_generated_and_persisted() (+20 more)

### Community 26 - "get_settings"
Cohesion: 0.08
Nodes (18): AnalysisTypeOut, AnalyzeResponse, FindingOut, analyze(), _assess_external_eye(), _find_duplicate(), _findings(), get_analysis() (+10 more)

### Community 27 - "Duplicate Retry Tests"
Cohesion: 0.11
Nodes (15): engine_calls(), post(), test_a_different_patient_is_a_new_exam(), test_a_key_takes_precedence_over_the_fingerprint(), test_blank_patient_id_retry_keeps_the_generated_code(), test_blank_patient_id_retry_replays_the_same_exam(), test_blank_patient_id_retry_with_no_eye_also_replays(), test_blank_patient_id_still_separates_the_two_eyes() (+7 more)

### Community 28 - "ResultHero.kt"
Cohesion: 0.07
Nodes (17): drawEyeLayers(), drawLayer(), ease(), explodeAt(), EyeLayer, EyeLayersAnimation(), glowAt(), InfoTile() (+9 more)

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
Cohesion: 0.16
Nodes (32): FakeAnthropic, assert_clean(), assert_lossless_copy(), cmyk_jpeg(), exif_blob(), header_segments(), insert_segment(), jpeg_with() (+24 more)

### Community 34 - "Integration Auth Tests"
Cohesion: 0.13
Nodes (10): keyed_client(), test_a_configured_key_logs_no_such_warning(), test_a_second_client_without_default_headers_is_anonymous(), test_api_paths_are_all_guarded(), test_auth_rejection_never_reaches_the_database(), test_comparison_is_constant_time(), test_every_open_path_answers_without_a_key(), test_only_the_api_router_carries_the_dependency() (+2 more)

### Community 36 - "test_logging.py"
Cohesion: 0.08
Nodes (39): purge_app_modules(), _build_app(), _cleanup_app(), _is_app_line(), _named_handlers(), _probe_code(), _probe_lines(), _propagation_restored() (+31 more)

### Community 38 - "Error Envelope Tests"
Cohesion: 0.16
Nodes (12): assert_envelope(), test_bad_eye_value_is_422(), test_empty_upload_is_invalid_image(), test_engine_failure_is_500_inference_error(), test_method_not_allowed_still_uses_the_envelope(), test_missing_file_part_is_a_string_detail_422(), test_no_error_response_ever_has_a_list_detail(), test_oversized_upload_is_413() (+4 more)

### Community 39 - "Rate Limit Tests"
Cohesion: 0.07
Nodes (24): _header(), RateLimitMiddleware, _explode(), _rendered(), test_dedup_failure_log_has_no_photo_hash(), test_postgres_engine_hides_bound_values(), test_rate_limit_new_bucket_log_has_no_ip(), inner() (+16 more)

### Community 40 - "PendingUploadRepository"
Cohesion: 0.12
Nodes (3): PendingUploadEntity, PendingUploadRepository, UploadWorker

### Community 41 - "run_claude_eval.py"
Cohesion: 0.06
Nodes (30): load_system_prompt(), ClaudeHTTPClient, _at_least(), _ci(), estimate_input_tokens(), evaluate(), bounded(), screen() (+22 more)

### Community 42 - "main"
Cohesion: 0.15
Nodes (7): ExternalEyeDataset, load_images(), main(), metrics(), normalize(), predict(), seed_all()

### Community 43 - "Contract Auth Tests"
Cohesion: 0.18
Nodes (11): anonymous(), test_correct_key_is_accepted(), test_exams_list_is_guarded_too(), test_head_root_answers_with_a_wrong_key(), test_head_root_answers_without_a_key(), test_health_is_open(), test_key_prefix_is_not_enough(), test_missing_key_is_401() (+3 more)

### Community 44 - "Predict Contract Tests"
Cohesion: 0.16
Nodes (15): body(), test_all_fifteen_legacy_keys_present(), test_body_validates_against_the_frozen_schema(), test_decision_and_quality_are_in_the_frozen_enums(), test_disclaimer_is_the_frozen_string(), test_exactly_seventeen_keys_and_nothing_invented(), test_eye_is_optional_and_echoed_as_null(), test_field_types() (+7 more)

### Community 45 - "base.py"
Cohesion: 0.10
Nodes (9): report(), ReportIn, _build(), _connect_args(), get_engine(), get_session(), get_session_factory(), init_db() (+1 more)

### Community 46 - "tests/conftest.py"
Cohesion: 0.22
Nodes (8): authed_client(), blurry_jpeg_bytes(), _build_app(), client(), dark_jpeg_bytes(), norefer_jpeg_bytes(), _purge_app_modules(), text_file_bytes()

### Community 47 - "Focus Shift Exercise"
Cohesion: 0.14
Nodes (8): Completed, FocusPhase, Far, Near, FocusShiftUiState, FocusShiftViewModel, Idle, Running

### Community 48 - "Eye Symmetry Analysis"
Cohesion: 0.32
Nodes (3): EyeSymmetryAnalyzer, EyeSymmetrySample, EyeSymmetryAnalyzerTest

### Community 49 - "ScreeningHistoryDatabase"
Cohesion: 0.13
Nodes (5): Android app (composeApp/), Commands (run from repo root), local.properties (repo root, git-ignored, never commit), Things that bite, ScreeningHistoryDatabase

### Community 50 - "observability.py"
Cohesion: 0.08
Nodes (10): _insert(), record_failed_upload(), bind(), _clean(), _error_code(), _header(), put(), RequestLogMiddleware (+2 more)

### Community 52 - "test_structured_logging.py"
Cohesion: 0.13
Nodes (27): _client_headers(), configured(), _events(), _external_eye_payload(), _lines(), test_a_cancelled_call_is_its_own_outcome(), test_a_cancelled_fundus_call_still_writes_its_claude_call(), test_a_line_is_one_json_object() (+19 more)

### Community 54 - "Superpowers Design Docs"
Cohesion: 0.14
Nodes (16): Release API URL Implementation Plan, checkReleaseSecrets Gradle guard task, RELEASE_API_URL local.properties setting, Security and PHI hardening implementation plan, Clean Architecture refactor design spec, Hilt NetworkModule, ScreeningRepository interface and ScreeningRepositoryImpl, ScreeningResult domain model and Decision enum (+8 more)

### Community 55 - "Follow-Dot Exercise"
Cohesion: 0.23
Nodes (5): Completed, FollowDotUiState, FollowDotViewModel, Idle, Running

### Community 56 - "run_external_eye_eval.py"
Cohesion: 0.09
Nodes (28): _ci(), classify_assessment(), display_code(), estimate_input_tokens(), evaluate(), bounded(), screen(), _fmt_num() (+20 more)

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
Cohesion: 0.15
Nodes (5): PomodoroPhase, BREAK, FOCUS, PomodoroState, PomodoroViewModel

### Community 61 - "Migration plan — Claude vision engine + Vercel deployment"
Cohesion: 0.10
Nodes (19): get_engine(), UnavailableEngine, 0. Goal and scope, 10. For the Android developer (not backend work), 1. Current state (audited), 2. Issues to fix during the migration, 4. Tests that legitimately change, 5. New tests (+11 more)

### Community 63 - "Predict Step Failure Tests"
Cohesion: 0.19
Nodes (16): upload(), test_blank_patient_id_is_treated_as_missing(), test_generated_code_is_persisted_not_just_returned(), test_generated_codes_are_distinct_per_exam(), test_missing_patient_id_gets_a_server_code(), test_provided_patient_id_is_echoed_verbatim(), _explode(), _explode_disk() (+8 more)

### Community 64 - "test_admin_key.py"
Cohesion: 0.15
Nodes (25): admin_warnings(), assert_forbidden(), _clean_env(), make_exam(), open_app(), _open(), paths(), secured() (+17 more)

### Community 66 - "Blink & Palm Exercise"
Cohesion: 0.19
Nodes (7): BlinkingRunning, BlinkPalmUiState, BlinkPalmViewModel, Completed, Idle, PalmingRunning, runPhase()

### Community 67 - "crud.py"
Cohesion: 0.14
Nodes (12): create_exam_with_result(), create_failed_upload(), _create_patient_with_generated_code(), generate_patient_code(), get_or_create_patient(), _newest_exam_within(), _select_by_patient_code(), new_uuid() (+4 more)

### Community 68 - "Screen Routes"
Cohesion: 0.12
Nodes (16): Screen, About, AnalysisCapture, AnalysisResult, AnalysisTypes, BlinkPalm, Camera, EyeCareMenu (+8 more)

### Community 70 - "Admin Dashboard"
Cohesion: 0.22
Nodes (5): _absolute(), fetch_exam(), fetch_exams(), _headers(), _table_row()

### Community 71 - "ScreeningViewModelTest.kt"
Cohesion: 0.06
Nodes (14): PendingUploadStore, configureApi(), PredictPolling, PredictResponse, TaskResponse, TaskStatusResponse, AnalysisApiTest, ApiServiceTest (+6 more)

### Community 72 - "make_assessment"
Cohesion: 0.17
Nodes (29): make_assessment(), assert_ungradable(), run(), test_graded_results_are_good_quality_and_ungradable_are_poor(), test_rule1_gate_failure_equals_the_frozen_decide(), test_rule1_gate_failure_text_is_the_generic_one(), test_rule1_no_assessment_equals_the_frozen_decide(), test_rule2_non_fundus_is_ungradable_with_the_fundus_text() (+21 more)

### Community 74 - "analyzer.py"
Cohesion: 0.14
Nodes (13): Analyzer, colour_cue(), get_analyzer(), is_real_model_available(), MockAnalyzer, model_path(), OnnxAnalyzer, _softmax() (+5 more)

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
Cohesion: 0.23
Nodes (5): _explode(), test_a_read_failure_does_not_masquerade_as_persistence_error(), test_failed_write_leaves_no_exam_in_the_history(), test_media_written_before_a_failed_write_is_not_advertised(), test_retry_after_recovery_yields_exactly_one_row()

### Community 80 - "errors.py"
Cohesion: 0.18
Nodes (9): _detail_for(), _envelope(), _name_for(), register_handlers(), _api_error(), _http(), _unhandled(), _validation() (+1 more)

### Community 81 - "Engine Spy Safety Test"
Cohesion: 0.32
Nodes (5): _landmine(), test_blurry_image_never_reaches_the_engine(), test_dark_image_never_reaches_the_engine(), test_the_landmine_really_does_fire_on_a_gradable_image(), test_the_quality_gate_sees_the_full_image_not_the_crop()

### Community 82 - "analysis_crud.py"
Cohesion: 0.22
Nodes (8): _read(), analysis_to_wire(), create_analysis(), get_analysis(), list_analyses(), Analysis, AuditLog, Base

### Community 83 - "Clean Code Principles"
Cohesion: 0.20
Nodes (3): Clean Code, SOLID, DRY, KISS guide (Kotlin/Android), Code review checklist and AI assistant prompt, Test coverage (ScreeningViewModelTest, ApiServiceTest, UI tests)

### Community 84 - "Eye Side Labels"
Cohesion: 0.31
Nodes (5): Eye, LEFT, RIGHT, eyeLabel(), eyeShortLabel()

### Community 85 - "models.py"
Cohesion: 0.22
Nodes (3): as_utc(), iso_z(), UtcDateTime

### Community 86 - "test_storage_switch.py"
Cohesion: 0.11
Nodes (19): FakeBlob, blob_app(), BlobApp, png_bytes(), test_a_blob_failure_is_500_inference_error_and_nothing_is_stored(), test_a_replay_does_not_upload_again(), test_analyze_also_stores_in_blob(), test_async_flow_also_stores_in_blob() (+11 more)

### Community 88 - "test_analyze.py"
Cohesion: 0.15
Nodes (21): 2026-11-21 — Phase 0, confirmed by grep of `tests/`, Test impact, install(), _photo(), _post(), shadow_client(), test_analyze_requires_api_key(), test_blurry_photo_is_ungradable() (+13 more)

### Community 89 - "test_error_detail_is_string.py"
Cohesion: 0.35
Nodes (6): error_responses(), _explode(), test_every_error_path_returns_a_non_empty_string_detail(), test_inference_error_detail_is_a_string(), test_persistence_error_detail_is_a_string(), test_unauthorized_detail_is_a_string()

### Community 90 - "Stream Cap Regression"
Cohesion: 0.17
Nodes (9): MaxBodySizeMiddleware, test_raw_stream_cap_aborts_a_chunked_body(), never_called(), receive(), send(), test_raw_stream_cap_lets_a_small_body_through(), inner(), receive() (+1 more)

### Community 91 - "POST /predict flow (11 steps)"
Cohesion: 0.13
Nodes (12): Backend Spec v4 (Parallel Worktree Execution Plan), Agent A: inference (preprocess, quality, torch_engine, gradcam), Agent B: db (models, base, crud bodies), CRUD frozen signatures (create_exam_with_result, find_recent_duplicate), DB schema (patients, exams, results, audit_log), decide() decision logic (REFER/NO_REFER/UNGRADABLE), Frozen interface kit (schemas, engine Protocol, CRUD signatures), InferenceEngine Protocol and get_engine factory (+4 more)

### Community 92 - "Model & Asset READMEs"
Cohesion: 0.13
Nodes (13): PredictResponse schema (15 legacy keys + request_id, mode), Android README (EYE DETECT AI app), Android stack (Compose, CameraX, Retrofit/OkHttp, Coil), Eye exercises, 20-20-20 reminder, Pomodoro, Result sharing via Intent.ACTION_SEND, 3-screen flow (Patient, Camera, Result), Traffic-light result with confidence and Grad-CAM heatmap, Model training README (+5 more)

### Community 93 - "test_analyze.py"
Cohesion: 0.22
Nodes (19): _analyzer(), _external_eye_type(), FakeClaudeClient, _payload(), _response(), test_app_lifespan_closes_claude_http_clients(), test_assess_accepts_a_top_finding_tied_with_another_code(), test_assess_accepts_all_classes_and_a_valid_gradable_result() (+11 more)

### Community 94 - "Android PLAN.md (Keyingi ishlar rejasi)"
Cohesion: 0.13
Nodes (16): Agent C: api (main, predict, exams, security, storage), Android client evidence appendix (file:line cites at f6e4a0c), Health endpoints (/health, /live, /ready), Android PLAN.md (Keyingi ishlar rejasi), X-API-Key authInterceptor, Compose back-stack navigation with rememberSaveable, ApiClient.ping() HEAD health check, friendly()/httpErrorMapping showing detail (+8 more)

### Community 95 - "test_failed_uploads.py"
Cohesion: 0.12
Nodes (18): FailedUpload, _analyze(), _answer(), test_a_fundus_photo_sent_as_external_eye_is_ungradable_not_500(), test_an_invalid_gradable_external_eye_answer_is_still_500_and_not_stored(), _failed_rows(), _invalid_eye_answer(), _photos() (+10 more)

### Community 96 - "AnalysisViewModel"
Cohesion: 0.15
Nodes (6): AnalysisUiState, AnalysisViewModel, Error, Idle, Loading, Success

### Community 97 - "test_claude_http.py"
Cohesion: 0.18
Nodes (11): call(), make_client(), test_key_is_not_in_the_client_repr(), test_no_anthropic_sdk_import_in_app_or_eval(), test_no_automatic_retry(), test_non_2xx_raises_with_status_and_error_type(), test_non_json_error_body_still_raises_cleanly(), test_per_call_timeout_is_applied() (+3 more)

### Community 98 - "test_claude_wiring.py"
Cohesion: 0.12
Nodes (24): Result, claude_app(), ClaudeApp, result_rows(), test_dark_image_makes_no_claude_call(), test_dedup_replay_makes_exactly_one_claude_call(), test_engine_failure_is_500_inference_error_and_nothing_is_stored(), test_graded_no_refer() (+16 more)

### Community 99 - "Prompts for Claude Code — Claude engine migration"
Cohesion: 0.11
Nodes (17): 1a. Tests (Sonnet / Haiku), 1b. Implementation (Opus), 1c. Review (reviewer model), 2a. Tests (Sonnet), 2b. Implementation (Opus), 2c. Review (reviewer model), 3a. Tests (Sonnet), 3b. Implementation (Opus) (+9 more)

### Community 101 - "EYE DETECT AI — Android integration guide"
Cohesion: 0.11
Nodes (18): 10. Trying it out, 11. More, 1. Quick start, 2.1 Correlation headers (optional, recommended), 2. Authentication, 3. Endpoints the app uses, 4.1 Request: `multipart/form-data`, 4.2 Async flow (recommended) (+10 more)

### Community 102 - "MainActivity.kt"
Cohesion: 0.07
Nodes (13): ExerciseStats, isToday(), ReminderSettings, AppRoot(), cleanupStaleCaptures(), MainActivity, AboutCard(), AboutScreen() (+5 more)

### Community 105 - "Settings"
Cohesion: 0.08
Nodes (15): Settings, 12. Phase 0 decisions (approved 2026-11-21), 3.10 Requirements (Phase 1), 3.11 Vercel files (Phase 3), 3.1 Request flow (`POST /api/v1/predict`, step numbers as in `predict.py`), 3.2 Config (`app/config.py`), 3.3 Engine (`app/inference/claude_engine.py`, new), 3.4 Output schema (`app/inference/assessment.py`, new) (+7 more)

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
Cohesion: 0.17
Nodes (6): Fundus, main(), metrics(), normalise(), predict(), seed_all()

### Community 119 - "Camera and quality control (FrameQualityAnalyzer)"
Cohesion: 0.50
Nodes (3): Camera and quality control (FrameQualityAnalyzer), BitmapLoader.compressForUpload, PupilHeuristics with MediaPipe IrisLandmarker

### Community 120 - "Parallel worktree execution model (Phase 0 / Phase 1 / Phase 2)"
Cohesion: 0.12
Nodes (13): backend CLAUDE.md (agent rules), Two input domains reach engine.predict (RGB HWC vs normalised CHW), backend README.md, DERETFound_DR_APTOS2019 staged checkpoint (unvalidated), Device policy (cpu default, mps dev-only), SPEC.md (EYE DETECT AI Backend v4 spec), Agent A - inference (preprocess, quality, torch_engine, gradcam), Agent C - api (main, predict, exams, storage, security) (+5 more)

### Community 121 - "docker-compose.yml (api, admin, postgres services)"
Cohesion: 0.21
Nodes (10): docker-compose.yml (api, admin, postgres services), compose admin service (streamlit), compose api service, compose postgres service (prod profile), Agent D - ops (Docker, admin, scripts, CI, README), Frozen interface kit (schemas, engine Protocol, crud signatures), backend-ci.yml workflow, CI docker build + compose smoke job (+2 more)

### Community 122 - "test_predict_async.py"
Cohesion: 0.24
Nodes (10): _submit(), test_a_failing_dedup_lookup_is_500_inference_error(), test_a_resent_payload_replays_the_stored_exam(), test_async_flow_returns_the_same_wire_shape_as_sync(), test_bad_input_is_rejected_synchronously(), test_engine_failure_is_an_immediate_500_and_nothing_is_stored(), test_invalid_eye_is_rejected_synchronously(), test_missing_eye_stays_null_instead_of_defaulting_to_right() (+2 more)

### Community 124 - "Migration notes"
Cohesion: 0.09
Nodes (18): ClaudeExternalEyeOutputError, 2026-11-21 — Phase 0, at `d339fc5` (kit commit on `main` @ `212f773`), 2026-11-22 — local run with the real key (closes Phase 2's manual check), Baseline, Edit map, Eval results, External-eye evaluation, first real run (2026-12-08), External-eye probability-sum fix (2026-12-09) (+10 more)

### Community 125 - "analysis_crud.py"
Cohesion: 0.20
Nodes (17): _build_synthetic_tree(), _make_jpeg(), prep(), test_average_hash_identical_and_near_duplicate(), test_detect_near_duplicates_reports_reencoded_pair(), test_docstring_notes_no_patient_id(), test_extract_zip_safe_rejects_path_traversal(), test_find_class_root_direct_and_nested() (+9 more)

### Community 126 - "AnalysisApi.kt"
Cohesion: 0.15
Nodes (6): AnalysisApi, AnalysisFinding, AnalysisTypeInfo, AnalysisTypes, AnalyzeResponse, KtorAnalysisApi

### Community 128 - "prepare_external_eye_kaggle.py"
Cohesion: 0.20
Nodes (9): Candidate, clean(), label_for(), main(), sample(), scan(), write_outputs(), average_hash() (+1 more)

### Community 130 - "smoke_claude.sh"
Cohesion: 0.42
Nodes (10): expect(), expect_analysis(), fail(), find_image(), green(), pass(), post(), red() (+2 more)

### Community 131 - "synthetic.py"
Cohesion: 0.22
Nodes (8): main(), blurry_jpeg(), calibrated_jpeg(), dark_jpeg(), encode_jpeg(), norefer_jpeg(), not_an_image(), refer_jpeg()

### Community 135 - "build_client"
Cohesion: 0.26
Nodes (5): build_client(), cyrillic_key_client(), shadow_client(), small_cap_client(), test_shadow_never_replays_a_stored_mock_exam()

### Community 136 - "_install_in_memory_crud"
Cohesion: 0.31
Nodes (6): _install_in_memory_crud(), create_exam_with_result(), find_by_idempotency_key(), find_recent_duplicate(), _fresh(), _wire_row()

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
Cohesion: 0.25
Nodes (9): refer_jpeg_bytes(), _percentile(), _predict(), test_four_concurrent_predicts_each_finish_under_25s(), one(), test_mock_predict_p95_under_300ms(), test_the_semaphore_is_released_under_concurrency(), one() (+1 more)

### Community 144 - "_FakeSession"
Cohesion: 0.29
Nodes (3): _build_db_base(), get_session(), _FakeSession

### Community 145 - "prepare_dr.py"
Cohesion: 0.43
Nodes (3): convert(), main(), to_pixels()

### Community 146 - "db"
Cohesion: 0.25
Nodes (7): Abnormal vs normal (in-catalogue only), Claude external-eye eval — 2026-12-08, claude-sonnet-5-5, external-eye-prompt-v1, Confusion matrix (rows = true code, columns = outcome), Limitations, Out-of-catalogue predictions (`Uveitis` -> `out_of_catalogue`), Strict per-class metrics (in-catalogue only), Ungradable rate, latency, tokens, and cost

### Community 148 - "Eye Detect AI — Claude Code migration kit"
Cohesion: 0.40
Nodes (4): Before you show results to anyone, Eye Detect AI — Claude Code migration kit, How to use it, What is inside

### Community 149 - "_wire"
Cohesion: 0.22
Nodes (5): _wire(), Exam, exam_to_wire(), static_url(), 2026-11-22 — Phase 3 (Vercel-ready, not deployed)

### Community 150 - "functions"
Cohesion: 0.50
Nodes (3): maxDuration, functions, app/main.py

### Community 153 - "ClaudeExternalEyeAnalyzer"
Cohesion: 0.12
Nodes (13): ClaudeExternalEyeAnalyzer, _close_schema(), external_eye_json_schema(), external_eye_probs(), _usable(), Data, External-eye evaluation, How to run (+5 more)

### Community 155 - "test_claude_call_line_fields_and_no_secrets"
Cohesion: 0.60
Nodes (3): _call_records(), test_claude_call_line_fields_and_no_secrets(), test_quality_gate_failure_logs_no_claude_call()

### Community 158 - "predictAndAwait"
Cohesion: 0.23
Nodes (4): ApiService, predictAndAwait(), PredictFailedException, PredictTimeoutException

### Community 161 - "fewshot_input_tokens"
Cohesion: 0.29
Nodes (4): fewshot_blocks(), fewshot_input_tokens(), load_fewshot_examples(), test_few_shot_token_estimate()

### Community 162 - "Android client (ApiClient, ScreeningViewModel)"
Cohesion: 0.29
Nodes (4): Next phase deferred items (C7), Pointing a real phone at the backend (LAN IP, local.properties, ngrok), Android client (ApiClient, ScreeningViewModel), PredictResponse schema (15 legacy keys + request_id, mode)

### Community 163 - "fetch_skin.py"
Cohesion: 0.11
Nodes (10): main(), _pixel_hash(), test_report_is_stored(), test_report_rejects_bad_input(), main(), download(), get_json(), main() (+2 more)

### Community 166 - "test_onnx_analyzer.py"
Cohesion: 0.15
Nodes (7): get_type(), overall_risk(), 11. Phase 5 (later): `/analyze` through Claude, test_high_risk_condition_escalates_even_when_not_top(), _FakeIO, _FakeSession, test_thread_counts_are_explicit_so_onnxruntime_never_pins_cpu_affinity()

### Community 170 - "decide() decision logic (threshold on server)"
Cohesion: 0.40
Nodes (3): Agent B - db (models, base, crud bodies), DB schema (patients, exams, results, audit_log), decide() decision logic (threshold on server)

## Knowledge Gaps
- **57 isolated node(s):** `Idle`, `Loading`, `Error`, `Home`, `Patient` (+52 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1047 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `upload()` connect `Predict Step Failure Tests` to `build_client`, `test_claude_call_line_fields_and_no_secrets`, `Duplicate Retry Tests`, `Audit Regression Tests`, `Integration Auth Tests`, `test_logging.py`, `Error Envelope Tests`, `Rate Limit Tests`, `post_predict`, `Contract Auth Tests`, `Predict Contract Tests`, `test_structured_logging.py`, `DB Failure Contract Tests`, `test_model_unavailable.py`, `Static Serving Integration`, `test_admin_key.py`, `Static Serving Contract`, `Ungradable Wire Tests`, `DB Failure Integration`, `Engine Spy Safety Test`, `test_storage_switch.py`, `test_analyze.py`, `test_error_detail_is_string.py`, `test_failed_uploads.py`, `test_claude_wiring.py`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **What connects `Idle`, `Loading`, `Error` to the rest of the system?**
  _57 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `EyeCareComponents.kt` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._
- **Why does `QualityLevel` connect `EyeComponents.kt` to `QualityLevel`, `Camera & Language UI`, `PupilHeuristics`, `QualityLevel`, `Eye Symmetry Analysis`, `History Screen UI`, `ScreeningViewModel.kt`, `PomodoroWorkerTest.kt`, `PupilHeuristicsTest`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Should `ApiClient.kt` be split into smaller, more focused modules?**
  _Cohesion score 0.1 - nodes in this community are weakly interconnected._
- **Why does `ApiClient` connect `ApiClient.kt` to `AnalysisViewModel`, `EyeComponents.kt`, `ScreeningViewModelTest.kt`, `PendingUploadRepository`, `PomodoroScreen.kt`, `ScreeningViewModel.kt`, `AnalysisApi.kt`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `Image Preprocessing` be split into smaller, more focused modules?**
  _Cohesion score 0.06892655367231638 - nodes in this community are weakly interconnected._