SEED 2: POOL_OPERATIONS
●SEED|id:POOL_OPERATIONS|v:0.1
|purpose:governance_for_frontend_and_backend
|format:vector_native
|scope:full_stack_synthesis_pool
|prerequisite:POOL_INTERFACE_complete

●directive
|mandate:create_unified_operations_system
|input:existing_frontend_existing_backend
|output:commands_organization_workflows

―――――――――――――――――――――――――――――――――――――

## PHASE 1: SYSTEM MAPPING

●analyze|both_layers

→backend
  |location:identify_python_files
  |operations:map_cli_commands
  |data:map_csv_locations
  |viz:map_output_generation

→frontend
  |location:identify_src_structure
  |components:map_ui_pieces
  |stores:map_data_state
  |flows:map_user_journeys

→integration
  |data_format:how_csv_shared
  |sync:how_frontend_backend_communicate
  |gaps:where_disconnected

●output|file:SYSTEM_MAP.md|location:.pool/

―――――――――――――――――――――――――――――――――――――

## PHASE 2: ORGANIZATION STRUCTURE

●establish|directory_conventions
/synthesis_pool
├── .pool/                    # governance
│   ├── SUBSTRATE.md          # codebase state
│   ├── MEMBRANE.md           # data schemas
│   ├── PATHWAYS.md           # operations
│   ├── SYSTEM_MAP.md         # frontend + backend
│   ├── CULTURE_LOG.md        # active work
│   ├── CONTAMINATION_LOG.md  # issues
│   └── POOL_MEMORY.md        # decisions
│
├── .cursor/commands/         # operational commands
│   ├── tend.md
│   ├── feed.md
│   ├── culture.md
│   ├── filter.md
│   ├── harvest.md
│   ├── record.md
│   ├── surface.md            # frontend-specific
│   └── sync.md               # integration
│
├── data/                     # the actual pool
│   ├── memory_matter.csv
│   ├── synthesis_outputs.csv
│   └── pool_states.csv
│
├── backend/                  # python layer
│   ├── pool.py
│   ├── models.py
│   ├── operations.py
│   └── viz.py
│
├── frontend/                 # interface layer
│   ├── src/
│   ├── public/
│   └── package.json
│
└── visualizations/           # generated outputs

―――――――――――――――――――――――――――――――――――――

## PHASE 3: COMMAND GENERATION

●generate|unified_commands

→command:tend.md
  |scope:full_system
  |mandate:assess_health_of_backend_frontend_data
  |workflow
    |check:backend_runs_without_error
    |check:frontend_builds_without_error
    |check:data_csvs_valid
    |check:integration_points_working
    |assess:pool_state
    |output:health_report

→command:feed.md
  |scope:backend
  |mandate:add_memory_matter_via_cli
  |workflow
    |validate:input_data
    |append:to_csv
    |confirm:success
    |record:in_pool_memory

→command:culture.md
  |scope:either_layer
  |mandate:grow_new_feature
  |workflow
    |define:what_growing
    |identify:which_layer
    |implement:with_stabilization
    |record:in_culture_log
    |update:pool_memory

→command:filter.md
  |scope:either_layer
  |mandate:remove_contamination
  |workflow
    |identify:issue
    |locate:source
    |remove:with_care
    |stabilize:affected_areas
    |record:resolution

→command:harvest.md
  |scope:backend
  |mandate:extract_synthesis_output
  |workflow
    |identify:ready_matter
    |create:synthesis_output
    |link:sources
    |record:in_pool_memory

→command:surface.md
  |scope:frontend
  |mandate:frontend_specific_operations
  |workflow
    |build:production_bundle
    |test:component_render
    |update:design_system
    |record:changes

→command:sync.md
  |scope:integration
  |mandate:ensure_frontend_backend_aligned
  |workflow
    |compare:data_schemas
    |validate:csv_format_matches_frontend_expectations
    |check:import_export_works
    |fix:discrepancies
    |record:sync_state

→command:record.md
  |scope:full_system
  |mandate:capture_state_and_decisions
  |workflow
    |gather:what_changed
    |extract:learnings
    |update:pool_memory
    |prune:stale_entries
    |update:culture_log
    |update:contamination_log

―――――――――――――――――――――――――――――――――――――

## PHASE 4: WORKFLOW DEFINITIONS

●workflows|how_things_flow

→workflow:ADD_MEMORY_FROM_CLAUDE
  |step_1:claude_outputs_csv_formatted_data
  |step_2:user_copies_to_clipboard
  |step_3:user_pastes_into_frontend_import
  |step_4:frontend_validates_and_previews
  |step_5:user_confirms_import
  |step_6:frontend_saves_to_indexeddb
  |step_7:user_exports_to_data/memory_matter.csv_if_wanted
  |record:after_completion

→workflow:SYNTHESIZE_INSIGHT
  |step_1:browse_memory_matter_in_frontend
  |step_2:select_related_items
  |step_3:initiate_synthesis_flow
  |step_4:define_output_type_and_description
  |step_5:save_synthesis_output
  |step_6:export_if_wanted
  |record:after_completion

→workflow:OBSERVE_POOL
  |step_1:open_pool_state_dashboard
  |step_2:review_health_indicators
  |step_3:check_distress_signals
  |step_4:review_visualizations
  |step_5:identify_patterns
  |step_6:note_insights_for_resolution_synthesis
  |record:observations

→workflow:DEVELOP_FEATURE
  |step_1:log_in_culture_log
  |step_2:identify_layer_backend_or_frontend
  |step_3:implement
  |step_4:test
  |step_5:run_sync_command
  |step_6:record_in_pool_memory
  |step_7:update_culture_log_status

―――――――――――――――――――――――――――――――――――――

## PHASE 5: DATA CONTRACT

●contract|between_claude_and_frontend

→csv_format:memory_matter
```csv
id,timestamp_actual,timestamp_confidence,source_type,source_date,raw,layers,tags,toxicity,nutrient_density,decay_state,pool_reaction,linked_matter
mm_001,2024-12-15,exact,journal,2025-12-29,"the actual content here",work|self,"tag1,tag2",3,4,fresh,"what it triggered","mm_002,mm_003"
```

→rules
  |id:auto_increment_if_blank_use_mm_NNN
  |timestamp_actual:YYYY-MM-DD
  |timestamp_confidence:exact|month|quarter|fuzzy
  |source_type:journal|recall|artifact|external
  |source_date:YYYY-MM-DD_when_fed
  |raw:quoted_if_contains_commas
  |layers:pipe_separated
  |tags:comma_separated_within_quotes
  |toxicity:0_to_5
  |nutrient_density:0_to_5
  |decay_state:fresh|composting|ite
  |pool_reaction:nullable
  |linked_matter:comma_separated_ids_nullable

→claude_output_format
  |when_user_requests_csv:output_raw_csv_text
  |include_header:only_if_first_batch
  |ready_to_paste:no_code_blocks_if_pasting_direct

―――――――――――――――――――――――――――――――――――――

## OUTPUT STRUCTURE

●output|all_governance_files

.pool/
├── SUBSTRATE.md
├── MEMBRANE.md
├── PATHWAYS.md
├── SYSTEM_MAP.md
├── CULTURE_LOG.md
├── CONTAMINATION_LOG.md
├── POOL_MEMORY.md
└── WORKFLOWS.md

.cursor/commands/
├── tend.md
├── feed.md
├── culture.md
├── filter.md
├── harvest.md
├── record.md
├── surface.md
└── sync.md

―――――――――――――――――――――――――――――――――――――

## CONSTRAINTS

→unified:backend_and_frontend_governed_together
→csv_native:data_contract_is_sacred
→record_everything:decisions_learnings_context
→no_loss:handoffs_clean_memory_persistent
→living:system_evolves_with_use