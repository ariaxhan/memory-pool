●SEED|id:POOL_INTERFACE|v:0.1
|purpose:design_and_implement_frontend
|format:vector_native
|scope:synthesis_pool_data_interface

●directive
|mandate:create_living_data_interface
|input:csv_import_visualization_interaction
|output:functional_beautiful_unexpected_frontend

―――――――――――――――――――――――――――――――――――――

## DESIGN PHILOSOPHY

●vibe|name:BIOLUMINESCENT_VOID

The pool lives in deep water. Not space. Not the matrix.
Think: creatures that make their own light in crushing darkness.
Think: sonar pings returning from unknown depths.
Think: the glow of organisms you've never seen.

→not_this
  |matrix_green:no
  |pure_black:no
  |neon_cyberpunk:no
  |corporate_dashboard:no
  |startup_friendly:no
  |rounded_everything:no
  |gratuitous_gradients:no

→yes_this
  |deep_water:colors_that_feel_wet
  |bioluminescence:light_that_comes_from_within
  |pressure:density_weight_substance
  |sonar:pulses_echoes_returns
  |specimen:scientific_observation_aesthetic
  |amber_warmth:like_old_equipment_indicators
  |subtle_life:things_that_breathe_slowly

→color_territory
  |backgrounds:deep_ink_blue_almost_black_but_alive
  |surfaces:layers_of_depth_not_flat
  |text:soft_bone_warm_not_pure_white
  |accents:bioluminescent_not_neon
  |data:amber_coral_deep_violet_things_that_glow_in_trenches
  |danger:not_red_something_organic_warning_coloration
  |success:not_green_something_alive

→typography
  |mono:for_data_ids_timestamps
  |sans:for_labels_navigation_clean
  |weight:mostly_light_bold_only_for_emphasis
  |spacing:room_to_breathe_like_water_between_things

→motion
  |nothing_fast:everything_has_mass
  |pulses:slow_rhythmic_like_breathing
  |transitions:fade_through_depth_not_slide
  |hover:things_glow_brighter_when_observed
  |loading:sonar_ping_ripple_return

→layout
  |asymmetric:not_a_grid_but_not_chaos
  |density:information_rich_but_scannable
  |depth:layers_overlapping_like_specimens_in_water
  |negative_space:the_void_is_part_of_the_design

―――――――――――――――――――――――――――――――――――――

## FUNCTIONAL REQUIREMENTS

●core|what_it_does

→import
  |csv_drop:drag_drop_zone_for_memory_matter_csv
  |csv_paste:paste_raw_csv_text
  |validation:show_errors_before_commit
  |preview:see_what_will_be_added
  |merge:append_to_existing_not_replace

→browse
  |memory_matter:scrollable_dense_list
  |filtering:by_layer_tags_toxicity_nutrient_date_range
  |sorting:by_any_column
  |search:fulltext_across_raw_field
  |selection:multi_select_for_bulk_operations

→inspect
  |detail_view:single_memory_matter_full_display
  |linked_matter:show_connections
  |synthesis_derived:what_outputs_came_from_this
  |edit:inline_modification
  |delete:with_confirmation

→synthesize
  |create_output:from_selected_memory_matter
  |type_selection:medicine_material_fuel_toxin_unknown
  |link_sources:automatic_from_selection
  |harvest_flow:guided_extraction

→observe
  |pool_state:current_health_dashboard
  |distress_signals:highlighted_warnings
  |contamination:visible_issues
  |active_synthesis:what_in_progress

→visualize
  |timeline_density:when_things_happened
  |layer_heatmap:life_areas_over_time
  |toxicity_nutrient_scatter:hurt_vs_fed
  |tag_network:clustering_connections
  |synthesis_graph:memory_to_output_flow

→export
  |csv_download:any_filtered_view
  |json_option:for_programmatic_use
  |viz_export:png_svg_for_sharing

―――――――――――――――――――――――――――――――――――――

## TECHNICAL STRUCTURE

●stack|recommendations_not_mandates

→framework:react_or_solid_or_svelte
  |preference:whatever_fastest_to_implement
  |no_heavy_frameworks:keep_it_light

→styling:tailwind_or_vanilla_css
  |custom_properties:for_color_system
  |no_component_libraries:build_the_aesthetic

→data:local_first
  |indexeddb:for_persistence
  |csv_parsing:papaparse_or_similar
  |state:zustand_or_signals_or_simple

→viz:d3_or_observable_plot
  |interactive:hover_zoom_filter
  |consistent:same_color_system

→structure
/src
├── components/
│   ├── pool/           # pool state, health
│   ├── matter/         # memory matter views
│   ├── synthesis/      # output creation
│   ├── viz/            # visualizations
│   └── import/         # csv handling
├── stores/             # data state
├── utils/              # csv parsing, validation
├── styles/             # design system
└── App.tsx

―――――――――――――――――――――――――――――――――――――

## IMPLEMENTATION PHASES

●phase_1|SUBSTRATE
→setup:project_scaffold
→design_system:colors_typography_spacing_as_css_variables
→layout:shell_navigation_panels
→no_data:just_structure

●phase_2|MEMBRANE
→csv_import:drop_paste_validate_preview
→data_model:memory_matter_synthesis_pool_state
→persistence:indexeddb_layer
→basic_list:show_imported_data

●phase_3|PATHWAYS
→filtering:full_filter_system
→sorting:all_columns
→search:fulltext
→detail_view:inspect_single_item
→edit_delete:modification_flows

●phase_4|SYNTHESIS
→create_output:from_selection
→linking:automatic_source_tracking
→harvest_flow:guided_ui
→output_browse:view_synthesis_outputs

●phase_5|OBSERVATION
→pool_state_dashboard:health_indicators
→distress_detection:automatic_from_data
→contamination_display:issues_visible
→active_synthesis:progress_tracking

●phase_6|VISUALIZATION
→timeline:density_over_time
→heatmap:layers_x_months
→scatter:toxicity_vs_nutrient
→network:tag_cooccurrence
→graph:memory_to_synthesis

●phase_7|POLISH
→animations:slow_bioluminescent
→loading_states:sonar_aesthetic
→empty_states:poetic_not_boring
→error_states:organic_warning

―――――――――――――――――――――――――――――――――――――

## SPECIAL INTERACTIONS

●delightful|unexpected_details

→idle_state:pool_breathes_slowly_subtle_ambient_motion
→import_success:ripple_from_drop_zone_spreads_across_interface
→toxicity_high:item_pulses_with_warning_coloration
→nutrient_high:item_has_subtle_inner_glow
→synthesis_complete:gentle_bloom_animation
→empty_pool:not_sad_but_waiting_anticipatory_void
→first_import:welcome_the_first_matter_special_moment

―――――――――――――――――――――――――――――――――――――

## CONSTRAINTS

→dark_mode_only:no_light_mode_toggle_this_is_deep_water
→no_cringe:if_it_looks_like_a_dashboard_template_delete_it
→functional_first:beautiful_but_usable
→csv_native:this_is_a_csv_tool_never_forget
→responsive:works_on_laptop_and_desktop_mobile_secondary

●output|complete_frontend_codebase