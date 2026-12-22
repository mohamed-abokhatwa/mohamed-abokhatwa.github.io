/* article-features.js — Progress Bar · Reading Time · Related Articles
                         Back-to-Top · LinkedIn Share · GA4 Event Tracking
   Include this script in every article page (before </body>) */

(function () {
  'use strict';

  /* ─────────────────────────────────────────────────────────────
     1.  ARTICLES DATA
     ───────────────────────────────────────────────────────────── */
  var ARTICLES = [
    { url:'your-pipeline-materials.html', title:'Your Pipeline in Another Material: Surge, Bore and the Energy Bill', cat:'pipeline', thumb:'your-pipeline-materials.webp', mins:9, tag:'Pipeline Design · Pipe Material · Your Main' },
    { url:'your-pipeline-water-age.html', title:'Your Pipeline, Standing Still: Water Age and Chlorine', cat:'pipeline', thumb:'your-pipeline-water-age.webp', mins:9, tag:'Pipeline Design · Water Quality · Your Main' },
    { url:'your-pipeline-pressure-test.html', title:'Your Pipeline on Test Day: Sections, Pressures and the Water It May Lose', cat:'pipeline', thumb:'your-pipeline-pressure-test.webp', mins:10, tag:'Pipeline Design · Pressure Testing · Your Main' },
    { url:'your-pipeline-part-flow.html', title:'Your Pipeline at Part Flow: Throttle, Drive or Switch Off?', cat:'pumps', thumb:'your-pipeline-part-flow.webp', mins:10, tag:'Pumps · Variable Speed · Your Main' },
    { url:'your-pipeline-air-valves.html', title:'Your Pipeline, Breathing: Where the Air Valves Go and How Big', cat:'pipeline', thumb:'your-pipeline-air-valves.webp', mins:11, tag:'Pipeline Design · Air Valves · Your Main' },
    { url:'your-pipeline-thrust-blocks.html', title:'Your Pipeline, Held in Place: Thrust at Every Bend', cat:'pipeline', thumb:'your-pipeline-thrust-blocks.webp', mins:11, tag:'Pipeline Design · Thrust Restraint · Your Main' },
    { url:'your-pipeline-pump-trip.html', title:'Your Pipeline After a Power Failure: A Surge Check Written for Your Main', cat:'surge', thumb:'your-pipeline-pump-trip.webp', mins:15, tag:'Surge Analysis · Interactive · Your Main' },
    { url:'your-pipeline-steady-state.html', title:'Your Pipeline, Running: The Steady-State Check', cat:'pipeline', thumb:'your-pipeline-steady-state.webp', mins:14, tag:'Pipeline Design · Steady State · Your Main' },
    { url:'surgespace-vs-hammer-pump-trip.html', title:'The Same Pump Trip in SurgeSpace and in HAMMER: Settings, Terms and What Should Match', cat:'surge', thumb:'surgespace-vs-hammer-pump-trip.webp', mins:10, tag:'Surge Analysis · SurgeSpace · HAMMER' },
    { url:'drawings-to-surge-model.html', title:'From Drawings to a Surge Model: Reading the Long Section and Checking Every Value', cat:'surge', thumb:'drawings-to-surge-model.webp', mins:10, tag:'Surge Analysis · Modelling · Quality' },
    { url:'hydropower-load-rejection-surge.html', title:'Hydropower Load Rejection: Gate Closure Time, Penstock Pressure, Overspeed and the Surge Shaft', cat:'surge', thumb:'hydropower-load-rejection-surge.webp', mins:10, tag:'Surge Analysis · Hydropower · Penstock' },
    { url:'swro-hp-pump-trip-surge.html', title:'SWRO High-Pressure Pump Trip and Start: Membrane Pressure Rates and the Permeate Line', cat:'surge', thumb:'swro-hp-pump-trip-surge.webp', mins:10, tag:'Surge Analysis · Desalination · SWRO' },
    { url:'looped-network-prv-transients.html', title:'Surge in Looped Distribution Networks: PRVs, Dead Ends and Demands', cat:'surge', thumb:'looped-network-prv-transients.webp', mins:10, tag:'Surge Analysis · Distribution Networks · PRV' },
    { url:'daily-operation-governing-hour.html', title:'The Governing Hour: From the Daily Operation Model to the Surge Run', cat:'surge', thumb:'daily-operation-governing-hour.webp', mins:9, tag:'Surge Analysis · Daily Operation · Pump Trip' },
    { url:'tower-pumped-riser-surge.html', title:'Pumped Risers in a 1,006 m Tower: Transfer Pump Trip, Check Valves and Vessels', cat:'surge', thumb:'tower-pumped-riser-surge.webp', mins:9, tag:'Surge Analysis · Tall Buildings · Transfer Riser' },
    { url:'least-cost-surge-protection-ga.html', title:'Least-Cost Surge Protection: the Genetic Algorithm Against the Engineer', cat:'surge', thumb:'least-cost-surge-protection-ga.webp', mins:9, tag:'Surge Protection · Optimisation · Genetic Algorithm' },
    { url:'hdpe-pvc-viscoelastic-surge.html', title:'Surge in HDPE and PVC Pipe: Wave Speed, Creep and Why the Swing Dies Away', cat:'surge', thumb:'hdpe-pvc-viscoelastic-surge.webp', mins:9, tag:'Surge Analysis · HDPE · Viscoelastic Pipe' },
    { url:'surge-tank-differential-surge-tank.html', title:'Surge Tanks: Plain, Throttled and Differential, Sized on the Mass Oscillation', cat:'surge', thumb:'surge-tank-differential-surge-tank.webp', mins:10, tag:'Surge Protection · Surge Tank · Mass Oscillation' },
    { url:'surge-anticipating-valve-vs-relief.html', title:'Surge Anticipating Valve or Relief Valve: Size, Timing and Where Each One Protects', cat:'surge', thumb:'surge-anticipating-valve-vs-relief.webp', mins:11, tag:'Surge Protection · SAV · Relief Valve' },
    { url:'valve-closure-gravity-main.html', title:'Valve Closure on a Gravity Main: Effective Closure Time and the Two-Stage Stroke', cat:'surge', thumb:'valve-closure-gravity-main.webp', mins:10, tag:'Surge Analysis · Valve Closure' },
    { url:'column-separation-cavity-collapse.html', title:'Column Separation and Cavity Collapse: Why the Surge Peak Is a Range', cat:'surge', thumb:'column-separation-cavity-collapse.webp', mins:11, tag:'Surge Analysis · Column Separation' },
    { url:'wastewater-force-main-surge.html', title:'Surge in Wastewater Force Mains: Plastic Pipe, Low Heads, Sewage Air Valves and Thousands of Cycles', cat:'surge', thumb:'wastewater-force-main-surge.webp', mins:14, tag:'Surge Analysis · Wastewater · Force Mains' },
    { url:'pump-start-stop-vfd-ramp-surge.html', title:'Pump Starts, Controlled Stops and Drive Ramps: Sizing Normal Operations from the Surge Model', cat:'surge', thumb:'pump-start-stop-vfd-ramp-surge.webp', mins:14, tag:'Surge Analysis · Normal Operations · VFD' },
    { url:'pipeline-filling-draining-restart-surge.html', title:'Filling, Draining and Restarting a Transmission Main: Air Valve Slam, Trapped Air and Safe Rates', cat:'surge', thumb:'pipeline-filling-draining-restart-surge.webp', mins:18, tag:'Surge Analysis · Filling · Air Valves' },
    { url:'transient-model-demands-network-detail.html', title:'Demands, Branches and Dead Ends in a Transient Model: What Skeletonisation Must Keep', cat:'surge', thumb:'transient-model-demands-network-detail.webp', mins:13, tag:'Surge Analysis · Network Detail · Demands' },
    { url:'booster-stations-series-surge.html', title:'Booster Stations in Series: When One Trip Becomes a Surge at Both Stations', cat:'surge', thumb:'booster-stations-series-surge.webp', mins:14, tag:'Surge Analysis · Booster Stations · Series' },
    { url:'transient-forces-pipe-supports.html', title:'Transient Forces on Pipe Supports and Bends: From HAMMER Heads to Loads the Structure Can Take', cat:'surge', thumb:'transient-forces-pipe-supports.webp', mins:14, tag:'Surge Analysis · Pipe Supports · Forces' },
    { url:'surge-sensitivity-uncertainty.html', title:'Sensitivity and Uncertainty in Surge Analysis: Bounding the Result Instead of Quoting One Number', cat:'surge', thumb:'surge-sensitivity-uncertainty.webp', mins:15, tag:'Surge Analysis · Sensitivity · Uncertainty' },
    { url:'surge-model-field-validation.html', title:'Validating a Surge Model with a Field Pump-Trip Test: Loggers, Wave Speed and Calibration', cat:'surge', thumb:'surge-model-field-validation.webp', mins:16, tag:'Surge Analysis · Field Test · Calibration' },
    { url:'surge-study-report-review-checklist.html', title:'The Surge Study Report: What to Deliver and What a Reviewer Checks', cat:'surge', thumb:'surge-study-report-review-checklist.webp', mins:18, tag:'Surge Analysis · Reporting · Review' },
    { url:'surge-envelope-pipe-pressure-limits.html', title:'Reading the Surge Envelope Against the Pipe’s Real Limits: PFA, PMA, Vacuum and Fatigue', cat:'surge', thumb:'surge-envelope-pipe-pressure-limits.webp', mins:17, tag:'Surge Analysis · Pressure Limits · EN 805' },
    { url:'pump-trip-data-inertia-specific-speed.html', title:'Pump Data for a Pump Trip: Inertia, Specific Speed and Four-Quadrant Curves', cat:'surge', thumb:'pump-trip-data-inertia-specific-speed.webp', mins:20, tag:'Surge Analysis · Pump Data · Inertia' },
    { url:'surge-model-time-step-convergence.html', title:'Is Your HAMMER Run Right? Time Step, Wave-Speed Adjustment, Convergence and Run Duration', cat:'surge', thumb:'surge-model-time-step-convergence.webp', mins:23, tag:'Surge Analysis · Model Checking · Time Step' },
    { url:'chilled-water-diversity-megatall.html', title:'Chilled-Water Diversity in Megatall Towers: Peak or Block, Per Use or Per Tower, and Which Components Get It', cat:'hvac', thumb:'chilled-water-diversity-megatall.webp', mins:30, tag:'HVAC · Chilled Water · Diversity' },
    { url:'wave-speed-surge-analysis.html', title:'Wave Speed in Surge Analysis: The Number That Sets the Surge but Barely Moves the Surge Vessel', cat:'surge', thumb:'wave-speed-surge-analysis.webp', mins:37, tag:'Surge Analysis · Wave Speed · Pipe Materials' },
    { url:'surge-vessel-differential-orifice.html', title:'The Differential Orifice: Why a Surge Vessel Should Empty Freely and Refill Slowly', cat:'surge', thumb:'surge-vessel-differential-orifice.webp', mins:36, tag:'Surge Analysis · Surge Vessel · Orifice Design' },
    { url:'surge-vessel-type-selection.html', title:'Bladder, Diaphragm or Air-over-Water: Choosing the Surge Vessel Type', cat:'surge', thumb:'surge-vessel-type-selection.webp', mins:37, tag:'Surge Analysis · Surge Vessel · Equipment Selection' },
    { url:'one-way-surge-tank-design.html', title:'One-Way Surge Tanks at the Knee: Cutting the Surge Vessel by Nearly Two-Thirds', cat:'surge', thumb:'one-way-surge-tank-design.webp', mins:33, tag:'Surge Analysis · One-Way Surge Tank · Pipeline Profile' },
    { url:'surge-relief-valve-sizing.html', title:'Surge Relief Valve Sizing: What a Valve at the Pump Can and Cannot Protect', cat:'surge', thumb:'surge-relief-valve-sizing.webp', mins:32, tag:'Surge Analysis · Surge Relief Valve · Pump Stations' },
    { url:'pump-inertia-flywheel-surge.html', title:'Pump Inertia and the Flywheel: When Spinning Mass Can Replace a Surge Vessel', cat:'surge', thumb:'pump-inertia-flywheel-surge.webp', mins:33, tag:'Surge Analysis · Pump Inertia · Flywheel' },
    { url:'choosing-surge-protection.html', title:'Choosing Surge Protection: Vessel, One-Way Tank, Relief Valve or Flywheel on the Same Pipeline', cat:'surge', thumb:'choosing-surge-protection.webp', mins:36, tag:'Surge Analysis · Surge Protection · Design Decisions' },
    { url:'six-kilowatt-litre-water-energy-tall-buildings.html', title:'The Six-Kilowatt Litre: What Water Really Costs by the Time It Reaches the Top of a Gulf Tower', cat:'desalination', thumb:'six-kilowatt-litre-water-energy-tall-buildings.webp', mins:18, tag:'Desalination · Water-Energy Nexus · Tall Buildings' },
    { url:'pools-wellness-mep-tall-buildings.html', title:'Pools & Wellness MEP in Megatall Buildings: Rooftop Evaporation, Turnover & the Load on the Roof', cat:'plumbing', thumb:'pools-wellness-mep-tall-buildings.webp', mins:14, tag:'Plumbing · Pools · Wellness' },
    { url:'refuse-chutes-waste-tall-buildings.html', title:'Refuse Chutes & Waste Handling in Megatall Buildings: Impact Energy, Odour Control & Noise', cat:'plumbing', thumb:'refuse-chutes-waste-tall-buildings.webp', mins:14, tag:'Plumbing · Refuse Chutes · Waste' },
    { url:'bms-controls-architecture-tall-buildings.html', title:'BMS & Controls Architecture for Megatall Buildings: Point Count, Field Networks & Trending', cat:'tallmep', thumb:'bms-controls-architecture-tall-buildings.webp', mins:14, tag:'Tall-Building Systems · BMS · Controls' },
    { url:'greywater-reuse-tall-buildings.html', title:'Greywater & Water Reuse in Megatall Buildings: Matching Source to Sink, Treatment & Dual Pipework', cat:'plumbing', thumb:'greywater-reuse-tall-buildings.webp', mins:14, tag:'Plumbing · Water Reuse · Greywater' },
    { url:'cooling-load-modelling-tall-buildings.html', title:'Cooling Load & Energy Modelling for Megatall Buildings: Façade Ratio, Solar by Height & Diversity', cat:'hvac', thumb:'cooling-load-modelling-tall-buildings.webp', mins:15, tag:'HVAC · Cooling Load · Energy Modelling' },
    { url:'fuel-oil-systems-tall-buildings.html', title:'Fuel Oil Systems for Generators & Fire Pumps in Megatall Buildings: Storage, Risers & Fuel Quality', cat:'tallmep', thumb:'fuel-oil-systems-tall-buildings.webp', mins:14, tag:'Tall-Building Systems · Fuel Oil · Standby Power' },
    { url:'atrium-smoke-control-tall-buildings.html', title:'Atrium Smoke Control in Tall Buildings: Filling Time, Plume Entrainment & the Make-Up Air Problem', cat:'fire', thumb:'atrium-smoke-control-tall-buildings.webp', mins:15, tag:'Fire Protection · Smoke Control · Atria' },
    { url:'water-treatment-building-systems.html', title:'Water Treatment for Building HVAC Systems: What Fouling Really Costs, Filtration & Corrosion Life', cat:'hvac', thumb:'water-treatment-building-systems.webp', mins:15, tag:'HVAC · Water Treatment · Fouling' },
    { url:'basement-dewatering-drainage-tall-buildings.html', title:'Deep Basement Dewatering & Drainage for Megatall Buildings: Inflow, Uplift & Safety-Critical Pumps', cat:'plumbing', thumb:'basement-dewatering-drainage-tall-buildings.webp', mins:15, tag:'Plumbing · Dewatering · Basement Drainage' },
    { url:'kitchen-exhaust-grease-risers-tall-buildings.html', title:'Kitchen Exhaust & Grease Risers in Tall Buildings: Transport Velocity, Turndown & Make-Up Air', cat:'hvac', thumb:'kitchen-exhaust-grease-risers-tall-buildings.webp', mins:14, tag:'HVAC · Kitchen Ventilation · Grease Risers' },
    { url:'mep-commissioning-tall-buildings.html', title:'Commissioning MEP in Megatall Buildings: Phased Handover, the Integrated Systems Test & Seasonal Returns', cat:'tallmep', thumb:'mep-commissioning-tall-buildings.webp', mins:15, tag:'Tall-Building Systems · Commissioning · Handover' },
    { url:'thermal-energy-storage-tall-buildings.html', title:'Thermal Energy Storage for Megatall Buildings: Ice vs Water, Peak Shaving & the Tariff That Pays for It', cat:'hvac', thumb:'thermal-energy-storage-tall-buildings.webp', mins:15, tag:'HVAC · Thermal Storage · Peak Shaving' },
    { url:'car-park-ventilation-tall-buildings.html', title:'Car Park Ventilation in Tall-Building Podiums: CO Dilution, Jet Fans, Fire Mode & the EV Question', cat:'hvac', thumb:'car-park-ventilation-tall-buildings.webp', mins:14, tag:'HVAC · Car Park Ventilation · Smoke Extract' },
    { url:'district-cooling-ets-tall-buildings.html', title:'District Cooling & Energy Transfer Stations for Megatall Buildings: Delta-T, Approach & Metering', cat:'hvac', thumb:'district-cooling-ets-tall-buildings.webp', mins:16, tag:'HVAC · District Cooling · ETS' },
    { url:'building-movement-mep-tall-buildings.html', title:'Building Movement & MEP in Megatall Buildings: Thermal Expansion, Column Shortening & Anchor Loads', cat:'tallmep', thumb:'building-movement-mep-tall-buildings.webp', mins:16, tag:'Tall-Building Systems · Movement · Riser Support' },
    { url:'domestic-hot-water-legionella-tall-buildings.html', title:'Domestic Hot Water & Legionella Control in Megatall Buildings: Temperature Regime, Recirculation & Storage', cat:'plumbing', thumb:'domestic-hot-water-legionella-tall-buildings.webp', mins:16, tag:'Plumbing · Hot Water · Legionella' },
    { url:'vibration-noise-control-tall-buildings.html', title:'Vibration & Noise Control for MEP in Megatall Buildings: Static Deflection, Flanking Paths & Plant-Room Acoustics', cat:'tallmep', thumb:'vibration-noise-control-tall-buildings.webp', mins:16, tag:'Tall-Building Systems · Vibration · Acoustics' },
    { url:'vertical-transportation-mep-tall-buildings.html', title:'Lifts & MEP in Megatall Buildings: Machine-Room Heat, Piston Effect & Hoistway Pressurisation', cat:'tallmep', thumb:'vertical-transportation-mep-tall-buildings.webp', mins:16, tag:'Tall-Building Systems · Lifts · MEP Interfaces' },
    { url:'refrigerant-systems-tall-buildings.html', title:'Refrigerant Systems & VRF in Megatall Buildings: Flash Gas, Oil Return & the Concentration Limit', cat:'hvac', thumb:'refrigerant-systems-tall-buildings.webp', mins:16, tag:'HVAC · Refrigerant · VRF · ASHRAE 15' },
    { url:'cooling-towers-heat-rejection-tall-buildings.html', title:'Cooling Towers & Heat Rejection in Megatall Buildings: The Open Circuit, Wet-Bulb Approach & the Water Balance', cat:'hvac', thumb:'cooling-towers-heat-rejection-tall-buildings.webp', mins:18, tag:'HVAC · Cooling Towers · Heat Rejection' },
    { url:'outdoor-air-ventilation-tall-buildings.html', title:'Outdoor Air & Ventilation in Megatall Buildings: Wind Pressure, Intake Strategy, Energy Recovery & Filtration', cat:'hvac', thumb:'outdoor-air-ventilation-tall-buildings.webp', mins:17, tag:'HVAC · Ventilation · Outdoor Air' },
    { url:'mechanical-floors-tall-buildings.html', title:'Mechanical Floors in Megatall Buildings: Spacing, Zone Heights, Riser Economics & Layout', cat:'tallmep', thumb:'mechanical-floors-tall-buildings.webp', mins:17, tag:'Tall-Building Systems · Mechanical Floors' },
    { url:'domestic-water-tall-buildings.html', title:'Domestic Water Supply in Megatall Buildings: Demand, Pressure Zoning, PRVs & the Energy of Height', cat:'plumbing', thumb:'domestic-water-tall-buildings.webp', mins:18, tag:'Plumbing · Domestic Water · Tall Buildings' },
    { url:'chilled-water-pumps-tall-buildings.html', title:'Chilled-Water Pumps in Megatall Buildings: Static vs Friction Head, Pressure Zoning, Heat-Exchanger Cascades & Part-Load Control', cat:'hvac',        thumb:'chilled-water-pumps-tall-buildings.webp', mins:20, tag:'HVAC \u00b7 Chilled Water \u00b7 Pump Selection' },
    { url:'stack-effect-tall-buildings.html',        title:'Stack Effect in Megatall Buildings: The Neutral Plane, Door Forces, Shaft Compartmentation & the Energy Penalty', cat:'hvac',        thumb:'stack-effect-tall-buildings.webp',        mins:19, tag:'Building Physics \u00b7 Stack Effect \u00b7 Tall Buildings' },
    { url:'firefighting-tall-buildings.html',        title:'Firefighting in Megatall Buildings: Pressure Zones, Standpipes, Stack Effect & Smoke Control',            cat:'fire',        thumb:'firefighting-tall-buildings.webp',        mins:18, tag:'Fire Protection · Megatall Buildings' },
    { url:'drainage-stormwater-tall-buildings.html', title:'Drainage & Stormwater in Tall Buildings: Stacks, Venting, Trap Seals & Siphonic Roofs',                  cat:'plumbing',    thumb:'drainage-stormwater-tall-buildings.webp', mins:17, tag:'Plumbing & Drainage · Tall Buildings' },
    { url:'chiller-plant-design.html',              title:'Chiller Plant Design: Configurations, Design Pitfalls & Installation Problems',                           cat:'hvac',        thumb:'chiller-plant-design.webp',            mins:16, tag:'HVAC & Cooling · Chiller Plant Design' },
    { url:'nrw-monitoring-netbase-wms.html',        title:'Monitoring & Controlling Non-Revenue Water with NETBASE WMS',                                            cat:'pipeline',    thumb:'nrw-monitoring-netbase-wms.webp',      mins:16, tag:'Non-Revenue Water · Smart Water · WMS' },
    { url:'non-revenue-water-leakage.html',        title:'Non-Revenue Water: The Water Balance, the ILI & the Economic Level of Leakage',                          cat:'pipeline',    thumb:'non-revenue-water-leakage.webp',       mins:14, tag:'Non-Revenue Water · Water Balance · ILI' },
    { url:'pressure-management-dma.html',          title:'Pressure Management & District Metered Areas (DMA)',                                                     cat:'pipeline',    thumb:'pressure-management-dma.webp',         mins:13, tag:'Distribution Design · Pressure Management · DMA' },
    { url:'distribution-network-looped-branched.html', title:'Distribution Network Design: Looped vs Branched',                                                    cat:'pipeline',    thumb:'distribution-network-looped-branched.webp', mins:13, tag:'Distribution Design · Looped vs Branched' },
    { url:'potable-pump-station-anatomy.html',     title:'Anatomy of a Large Potable-Water Pumping Station',                                                       cat:'pumps',       thumb:'potable-pump-station-anatomy.webp',    mins:14, tag:'Pump Engineering · Pumping Stations' },
    { url:'strategic-water-storage-sizing.html',   title:'Strategic Water Storage: Why We Store, and How Much',                                                   cat:'hydraulic',   thumb:'strategic-water-storage-sizing.webp',  mins:12, tag:'Hydraulic Design · Water Storage' },
    { url:'wastewater-pump-station-design.html',   title:'Wastewater Pump Station Design: Impellers, Wet Wells & Force Mains',                                    cat:'pumps',       thumb:'wastewater-pump-station-design.webp',  mins:12, tag:'Pump Engineering · Wastewater' },
    { url:'pump-life-cycle-cost.html',             title:'Life-Cycle Cost & Energy Efficiency: Where the Real Money Sits',                                        cat:'pumps',       thumb:'pump-life-cycle-cost.webp',            mins:11, tag:'Pump Engineering · Life-Cycle Cost' },
    { url:'reading-pump-curves.html',              title:'Reading Manufacturer Pump Curves Properly',                                                              cat:'pumps',       thumb:'reading-pump-curves.webp',             mins:13, tag:'Pump Engineering · Curve Reading' },
    { url:'parallel-series-pump-operation.html',   title:'Parallel & Series Operation and Pump Staging',                                                           cat:'pumps',       thumb:'parallel-series-pump-operation.webp',  mins:11, tag:'Pump Hydraulics · Parallel & Series' },
    { url:'system-head-curve-operating-point.html',title:'The System Head Curve & the Operating Point',                                                            cat:'pumps',       thumb:'system-head-curve-operating-point.webp',mins:10, tag:'Pump Hydraulics · System Curve' },
    { url:'surge-scenarios-pump-stations.html',    title:'Surge Scenarios in Pumping Stations, and Which One Governs the Design',                                 cat:'surge',       thumb:'surge-scenarios-pump-stations.webp',   mins:11, tag:'Hydraulic Transients · Surge Analysis' },
    { url:'hammer-transient-simulation-workflow.html', title:'Computing a Transient Simulation in Bentley HAMMER: A Step-by-Step Workflow',                           cat:'surge',       thumb:'hammer-transient-simulation-workflow.webp', mins:9, tag:'Transient Analysis · Bentley HAMMER' },
    { url:'hammer-transient-tips.html',             title:'Tips for Using HAMMER to Understand Interesting Transient Results',                                       cat:'surge',       thumb:'hammer-transient-tips.webp',           mins:12, tag:'Transient Analysis · Bentley HAMMER' },
    { url:'water-hammer-control-valve.html',       title:'Effect of Control Valve Closure Time on Water Hammer Intensity',                                          cat:'surge',       thumb:'water_hammer_control_valve_v2.webp',   mins:15, tag:'Transient Analysis · Water Hammer' },
    { url:'combination-air-valves.html',           title:'Design Criteria for Combination Air Valves in Long-Distance Transmission Mains',                          cat:'pipeline',    thumb:'combination_air_valves_design_criteria.webp', mins:14, tag:'Transmission Pipeline · Air Management' },
    { url:'surge-vessel.html',                     title:'Sizing the Hydropneumatic Surge Vessel in Water Transmission Pipelines',                                  cat:'surge',       thumb:'surge-vessel.webp',                    mins:37, tag:'Surge Analysis · Hydraulic Design' },
    { url:'hydraulic-mistakes.html',               title:'Common Mistakes in Hydraulic Modeling of Water Transmission Networks',                                    cat:'hydraulic',   thumb:'hydraulic_modeling_mistakes.webp',     mins:8,  tag:'Hydraulic Modeling · Pipeline Design' },
    { url:'pre-charge-pressure.html',              title:'The Pre-Charge Pressure of the Surge Vessel: How One Number Changes Everything',                         cat:'surge',       thumb:'IMG_4656.webp',                        mins:41, tag:'Surge Analysis · Surge Vessel Design' },
    { url:'above-ground-pipeline-design.html',     title:'Engineering Guide: Structural Design of Above-Ground Water Pipelines',                                   cat:'pipeline',    thumb:'above-ground-pipeline-design.webp',    mins:12, tag:'Structural Design · Pipeline Engineering' },
    { url:'control-valve-transients-hammer.html',  title:'FCVs and PRVs in a Surge Run: Locked, Acting or Closing',                                      cat:'surge',       thumb:'control-valve-transients-hammer.webp', mins:12, tag:'Surge Analysis · Control Valves · FCV and PRV' },
    { url:'boundary-conditions-reservoir-tank.html',title:'Reservoir, Tank or Demand: The Downstream End of a Surge Model',                               cat:'surge',       thumb:'boundary-conditions-reservoir-tank.webp',mins:10, tag:'Surge Analysis · Boundary Conditions' },
    { url:'carbon-steel-pipeline-cml.html',        title:'Structural Design Reference: Carbon Steel Pipelines with Cement Mortar Lining',                          cat:'pipeline',    thumb:'carbon-steel-pipeline-cml.webp',      mins:11, tag:'Structural Design · Pipeline Engineering' },
    { url:'npsh-water-infrastructure.html',        title:'Technical Design Guide: Mastering NPSH in Water Infrastructure',                                         cat:'pumps',       thumb:'npsh-water-infrastructure.webp',       mins:10, tag:'Pump Design · NPSH' },
    { url:'transient-analysis-scada.html',         title:'Surge and SCADA: What the Historian Records of a Pump Trip, and the Alarm That Matters',                    cat:'surge',       thumb:'transient-analysis-scada.webp',        mins:9,  tag:'Surge Analysis · SCADA · Live Data' },
    { url:'cavitation-prvs-fcvs.html',             title:'Technical Design Guide: Managing Cavitation in PRVs and FCVs',                                           cat:'hydraulic',   thumb:'cavitation-prvs-fcvs.webp',            mins:8,  tag:'Hydraulic Design · Cavitation' },
    { url:'wet-well-vortex-design.html',           title:'The Silent Pump Killer: Vortex Formation and Hydraulic Instability in Wet Well Design',                  cat:'pumps',       thumb:'wet-well-vortex-design.webp',          mins:9,  tag:'Pump Station Design · Wet Well' },
    { url:'vfd-myth-hydraulic-design.html',        title:"The VFD Myth: Why Variable Frequency Drives Aren't a 'Magic Fix' for Poor Hydraulic Design",             cat:'pumps',       thumb:'vfd-myth-hydraulic-design.webp',       mins:8,  tag:'Pump Engineering · VFD' },
    { url:'air-valves-pipeline-safety.html',       title:'Air Valves: Just Pipeline Accessories or the Ultimate Safety Guard?',                                    cat:'pipeline',    thumb:'air-valves-pipeline-safety.webp',      mins:9,  tag:'Pipeline Safety · Air Valve Design' },
    { url:'air-admission-networks.html',           title:'Air Valves on a Rising Main: The M51 Plan, Tested by a Surge Run',                             cat:'surge',       thumb:'air-admission-networks.webp',          mins:13,  tag:'Surge Analysis · Air Valves · AWWA M51' },
    { url:'top-hill-challenge.html',               title:'Managing the "Top Hill" Challenge in Water Transmission Lines',                                          cat:'pipeline',    thumb:'top-hill-challenge.webp',              mins:5,  tag:'Pipeline Design · Surge Analysis' },
    { url:'check-valve-hammer.html',               title:'Check Valve Slam: The Dynamic Characteristic, from the Surge Model to the Data Sheet',                        cat:'surge',       thumb:'check-valve-hammer.webp',              mins:12,  tag:'Surge Analysis · Check Valve · Procurement' },
    { url:'prv-altitude-valve-fcv.html',           title:'Understanding PRV, Altitude Valve, and FCV in Water Transmission Systems',                               cat:'hydraulic',   thumb:'prv-altitude-valve-fcv.webp',          mins:5,  tag:'Hydraulic Control · Valve Selection' },
    { url:'sustainable-pump-selection.html',       title:'Sustainable Pump Selection: Beyond the Duty Point',                                                      cat:'pumps',       thumb:'sustainable-pump-selection.webp',      mins:5,  tag:'Pump Engineering · Energy Efficiency' },
    { url:'steady-state-analysis.html',            title:'Steady State Analysis: The Foundation of Water Transmission Design',                                     cat:'hydraulic',   thumb:'steady-state-analysis.webp',           mins:5,  tag:'Hydraulic Modeling · Steady State' },
    { url:'surge-analysis-risk.html',              title:'Surge Risk at Concept Stage: Four Numbers, Three Runs and the Decisions They Fix',                        cat:'surge',       thumb:'surge-analysis-risk.webp',             mins:8,  tag:'Surge Analysis · Risk Management' },
    { url:'design-vs-reality.html',                title:'The Biggest Gap in Engineering: Design vs. Reality',                                                     cat:'leadership',  thumb:'design-vs-reality.webp',               mins:4,  tag:'Engineering Leadership · Field Experience' },
    { url:'engineering-decisions.html',            title:'Making Decisions Under Pressure: Lessons From the Field',                                                cat:'leadership',  thumb:'engineering-decisions.webp',           mins:4,  tag:'Engineering Leadership · Project Management' },
    { url:'envision-sustainability.html',          title:'Sustainability in Infrastructure: A Core Engineering Responsibility',                                    cat:'leadership',  thumb:'envision-sustainability.webp',         mins:4,  tag:'Sustainability · Envision' },
    { url:'infrastructure-at-scale.html',          title:'Managing Infrastructure at Scale: Beyond Technical Complexity',                                          cat:'leadership',  thumb:'infrastructure-at-scale.webp',         mins:4,  tag:'Engineering Leadership · Infrastructure' },
    { url:'sustainability-in-design.html',         title:'From Strategy to Specification: Integrating Sustainability in Engineering Design',                       cat:'leadership',  thumb:'sustainability-in-design.webp',        mins:4,  tag:'Sustainability · Design Coordination' },
    { url:'daf-swro-pretreatment.html',            title:'Technical Deep-Dive: Designing DAF for Large-Scale SWRO Pre-treatment',                                  cat:'desalination',thumb:'daf-swro-pretreatment.webp',           mins:10, tag:'Desalination · DAF · SWRO' },
    { url:'mega-swro-engineering.html',            title:'The Engineering of Scale: Why Standard Design Is Not Enough for Mega SWRO Plants',                       cat:'desalination',thumb:'mega-swro-engineering.webp',          mins:8,  tag:'Desalination · SWRO · Scale Engineering' },
    { url:'swro-pretreatment-dilemma.html',        title:'Design Reference: The Strategic Dilemma in SWRO Pre-treatment',                                          cat:'desalination',thumb:'swro-pretreatment-dilemma.webp',       mins:9,  tag:'Desalination · SWRO · UF' },
    { url:'ro-overdesign-paradox.html',            title:'The Over-Design Paradox: Are Your Safety Margins Actually Killing Your RO Plant?',                       cat:'desalination',thumb:'ro-overdesign-paradox.webp',          mins:7,  tag:'Desalination · RO · Design Philosophy' },
    { url:'chlorine-swro-disinfection.html',       title:'The Chlorine Journey: Disinfection Science in SWRO Plants',                                              cat:'desalination',thumb:'chlorine-swro-disinfection.webp',     mins:3,  tag:'Desalination · SWRO · Chlorination' },
    { url:'offshore-intake-design.html',           title:'Offshore Seawater Intake Design: Six Core Engineering Principles',                                       cat:'desalination',thumb:'offshore-intake-design.webp',          mins:3,  tag:'Desalination · Intake Design · Offshore' },
    { url:'ph-management-swro.html',               title:'pH Management: The Hidden Key to Sustainable SWRO Operation',                                            cat:'desalination',thumb:'ph-management-swro.webp',              mins:3,  tag:'Desalination · SWRO · pH' },
    { url:'onshore-intake-design.html',            title:'Onshore Intake Design: Bridging Hydraulic Theory and Field Reality',                                     cat:'desalination',thumb:'onshore-intake-design.webp',          mins:3,  tag:'Desalination · Intake Design · Onshore' },
    { url:'px-energy-recovery.html',               title:'PX Technology: How Energy Recovery Transformed Desalination Economics',                                  cat:'desalination',thumb:'px-energy-recovery.webp',              mins:3,  tag:'Desalination · Energy Recovery · PX' }
  ];

  /* ─────────────────────────────────────────────────────────────
     2.  GA4 EVENT HELPER
     ───────────────────────────────────────────────────────────── */
  function trackEvent(name, params) {
    if (typeof window.gtag === 'function') {
      window.gtag('event', name, params || {});
    }
  }

  /* ─────────────────────────────────────────────────────────────
     3.  READING PROGRESS BAR  +  article_read_complete event
     ───────────────────────────────────────────────────────────── */
  function initProgressBar() {
    var bar = document.createElement('div');
    bar.id = 'read-progress-bar';
    bar.setAttribute('role', 'progressbar');
    bar.setAttribute('aria-label', 'Reading progress');
    bar.style.cssText = [
      'position:fixed',
      'top:0',
      'left:0',
      'height:3px',
      'width:0%',
      'background:var(--accent,var(--accent))',
      'z-index:10001',
      'border-radius:0 2px 2px 0',
      'transition:width 0.08s linear',
      'pointer-events:none'
    ].join(';');
    document.body.insertBefore(bar, document.body.firstChild);

    var readFired = false;

    window.addEventListener('scroll', function () {
      var scrollTop = window.pageYOffset || document.documentElement.scrollTop;
      var docHeight = Math.max(
        document.body.scrollHeight,
        document.documentElement.scrollHeight
      ) - window.innerHeight;
      var pct = docHeight > 0 ? Math.min(100, (scrollTop / docHeight) * 100) : 0;
      bar.style.width = pct + '%';

      // Fire once when reader reaches 90%
      if (!readFired && pct >= 90) {
        readFired = true;
        trackEvent('article_read_complete', {
          page_title: document.title,
          page_path: window.location.pathname
        });
      }
    }, { passive: true });
  }

  /* ─────────────────────────────────────────────────────────────
     4.  READING TIME (auto-compute from article-body)
     ───────────────────────────────────────────────────────────── */
  function updateReadingTime() {
    var body = document.querySelector('.article-body');
    if (!body) return;
    var words = (body.innerText || body.textContent || '').trim().split(/\s+/).length;
    var mins  = Math.max(1, Math.ceil(words / 230));
    var byline = document.querySelector('.byline');
    if (!byline) return;
    var spans = byline.querySelectorAll('span');
    for (var i = 0; i < spans.length; i++) {
      if (spans[i].textContent.indexOf('min read') !== -1) {
        /* data-mins-fixed: keep the hand-set value (used when the auto count
           sits on a rounding boundary and flips between devices) */
        if (spans[i].hasAttribute('data-mins-fixed')) return;
        spans[i].textContent = mins + ' min read';
        return;
      }
    }
  }

  /* ─────────────────────────────────────────────────────────────
     5.  RELATED ARTICLES
     ───────────────────────────────────────────────────────────── */
  function getRelated() {
    var current = currentArticle();
    if (!current) return [];
    var page = current.url;

    var same = [];
    var other = [];
    for (var j = 0; j < ARTICLES.length; j++) {
      if (ARTICLES[j].url === page) continue;
      if (ARTICLES[j].cat === current.cat) same.push(ARTICLES[j]);
      else other.push(ARTICLES[j]);
    }
    same.sort(function(a, b){ return (a.mins - b.mins) || a.title.length - b.title.length; });
    var picks = same.slice(0, 3);
    if (picks.length < 3) picks = picks.concat(other.slice(0, 3 - picks.length));
    return picks.slice(0, 3);
  }

  function renderRelated() {
    var articles = getRelated();
    if (!articles.length) return;

    var ar = isAr();
    var html = [
      '<section class="related-articles-section">',
      '  <div class="related-articles-inner">',
      '    <div class="related-articles-header">',
      '      <span class="related-eyebrow">' + (ar ? 'تابع القراءة' : 'Continue Reading') + '</span>',
      '      <h2 class="related-title">' + (ar ? 'مقالات ذات صلة' : 'Related Articles') + '</h2>',
      '    </div>',
      '    <div class="related-grid">'
    ];

    articles.forEach(function (a) {
      a = localised(a);
      var safeTitle = a.title.replace(/"/g, '&quot;').replace(/'/g, '&#39;');
      html.push(
        '<a href="' + a.url + '" class="related-card" ' +
          'onclick="if(window.gtag)window.gtag(\'event\',\'related_article_click\',{item_id:\'' + a.url + '\',page_path:window.location.pathname})">',
        '  <div class="related-thumb">',
        '    <img src="' + a.thumb + '" alt="' + safeTitle + '" loading="lazy" onerror="this.parentElement.style.display=\'none\'">',
        '  </div>',
        '  <div class="related-card-body">',
        '    <span class="related-tag">' + a.tag + '</span>',
        '    <div class="related-card-title">' + a.title + '</div>',
        '    <div class="related-meta">' + a.mins + (ar ? arMin(a.mins) + (a.en ? ' · بالإنجليزية' : '') + ' &nbsp;&#8592;' : ' min read &nbsp;&#8594;') + '</div>',
        '  </div>',
        '</a>'
      );
    });

    html.push('    </div>', '  </div>', '</section>');

    var footer = document.querySelector('footer');
    if (footer) {
      footer.insertAdjacentHTML('beforebegin', html.join('\n'));
    }
  }

  /* ─────────────────────────────────────────────────────────────
     6.  ARTICLE ACTIONS  —  PDF download  +  LinkedIn share
     ───────────────────────────────────────────────────────────── */
  function injectArticleActions() {
    var byline = document.querySelector('.byline');
    if (!byline) return;

    var pageUrl  = window.location.href;
    var liUrl    = 'https://www.linkedin.com/sharing/share-offsite/?url=' + encodeURIComponent(pageUrl);
    var safePath = window.location.pathname.replace(/'/g, '');

    var wrap = document.createElement('div');
    wrap.className = 'article-actions-wrap';

    // PDF button
    var pdfBtn = document.createElement('button');
    pdfBtn.className = 'pdf-btn';
    var ar = isAr();
    pdfBtn.setAttribute('aria-label', ar ? 'تنزيل بصيغة PDF' : 'Download as PDF');
    pdfBtn.title = ar ? 'احفظ المقالة أو اطبعها بصيغة PDF' : 'Save or print this article as PDF';
    pdfBtn.innerHTML =
      '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/>' +
        '<polyline points="7 10 12 15 17 10"/>' +
        '<line x1="12" y1="15" x2="12" y2="3"/>' +
      '</svg> ' + (ar ? 'تنزيل PDF' : 'Download PDF');
    pdfBtn.addEventListener('click', function () {
      trackEvent('pdf_download', { page_title: document.title, page_path: window.location.pathname });
      window.print();
    });

    // LinkedIn share button
    var liBtn = document.createElement('a');
    liBtn.href = liUrl;
    liBtn.target = '_blank';
    liBtn.rel = 'noopener';
    liBtn.className = 'share-btn-li';
    liBtn.setAttribute('aria-label', ar ? 'شارك على LinkedIn' : 'Share on LinkedIn');
    liBtn.innerHTML =
      '<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">' +
        '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>' +
      '</svg> ' + (ar ? 'شارك على LinkedIn' : 'Share on LinkedIn');
    liBtn.addEventListener('click', function () {
      trackEvent('share', {
        method: 'linkedin',
        content_type: 'article',
        item_id: window.location.pathname
      });
    });

    wrap.appendChild(pdfBtn);
    wrap.appendChild(liBtn);

    // Insert the action row right after the byline
    byline.parentNode.insertBefore(wrap, byline.nextSibling);
  }

  /* ─────────────────────────────────────────────────────────────
     7.  BACK-TO-TOP BUTTON
     ───────────────────────────────────────────────────────────── */
  function initBackToTop() {
    var btn = document.createElement('button');
    btn.id = 'back-to-top';
    btn.setAttribute('aria-label', isAr() ? 'العودة إلى الأعلى' : 'Back to top');
    btn.title = isAr() ? 'العودة إلى الأعلى' : 'Back to top';
    btn.innerHTML =
      '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">' +
        '<polyline points="18 15 12 9 6 15"/>' +
      '</svg>';

    btn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
      trackEvent('back_to_top', { page_path: window.location.pathname });
    });

    document.body.appendChild(btn);

    window.addEventListener('scroll', function () {
      var scrolled = window.pageYOffset || document.documentElement.scrollTop;
      var visible  = scrolled > 500;
      btn.style.opacity       = visible ? '1' : '0';
      btn.style.pointerEvents = visible ? 'auto' : 'none';
      btn.style.transform     = visible
        ? 'translateX(-50%) translateY(0)'
        : 'translateX(-50%) translateY(10px)';
    }, { passive: true });
  }

  /* ─────────────────────────────────────────────────────────────
     8.  FAB TRACKING  —  WhatsApp + Book Consultation clicks
     ───────────────────────────────────────────────────────────── */
  /* FAB clicks (WhatsApp, consultation) are tracked site-wide in theme.js. */

  /* ─────────────────────────────────────────────────────────────
     9.  CSS
     ───────────────────────────────────────────────────────────── */
  function injectCSS() {
    var style = document.createElement('style');
    style.textContent = [

      /* ── Related articles ── */
      '.related-articles-section{',
      '  padding:60px 24px 80px;',
      '  background:var(--bg-2,var(--bg-2));',
      '  border-top:1px solid var(--border,rgba(0,0,0,0.08));',
      '}',
      '.related-articles-inner{',
      '  max-width:var(--max-w,1100px);',
      '  margin:0 auto;',
      '}',
      '.related-articles-header{ margin-bottom:36px; }',
      '.related-eyebrow{',
      '  display:block;',
      '  font-size:11px;',
      '  font-weight:600;',
      '  letter-spacing:0.1em;',
      '  text-transform:uppercase;',
      '  color:var(--accent,var(--accent));',
      '  margin-bottom:10px;',
      '}',
      '.related-title{',
      '  font-size:clamp(24px,3vw,34px);',
      '  font-weight:600;',
      '  letter-spacing:-0.02em;',
      '  color:var(--text-primary,var(--text-primary));',
      '  margin:0;',
      '}',
      '.related-grid{',
      '  display:grid;',
      '  grid-template-columns:repeat(3,1fr);',
      '  gap:16px;',
      '}',
      '.related-card{',
      '  display:flex;',
      '  flex-direction:column;',
      '  background:var(--glass,rgba(255,255,255,0.72));',
      '  backdrop-filter:var(--blur,blur(20px));',
      '  -webkit-backdrop-filter:var(--blur,blur(20px));',
      '  border:1px solid var(--glass-border,rgba(255,255,255,0.5));',
      '  border-radius:var(--radius,16px);',
      '  box-shadow:var(--shadow-glass,0 4px 24px rgba(0,0,0,0.06));',
      '  text-decoration:none;',
      '  overflow:hidden;',
      '  transition:transform 0.2s ease, box-shadow 0.2s ease;',
      '}',
      '.related-card:hover{',
      '  transform:translateY(-3px);',
      '  box-shadow:0 12px 36px rgba(0,0,0,0.12);',
      '}',
      '.related-thumb{',
      '  width:100%;',
      '  height:140px;',
      '  overflow:hidden;',
      '  background:var(--bg-4,#e8e8ed);',
      '  flex-shrink:0;',
      '}',
      '.related-thumb img{',
      '  width:100%;',
      '  height:100%;',
      '  object-fit:cover;',
      '  display:block;',
      '  filter:grayscale(80%);',
      '  opacity:0.85;',
      '  transition:filter 0.35s ease, opacity 0.35s ease;',
      '}',
      '.related-card:hover .related-thumb img{',
      '  filter:grayscale(0%);',
      '  opacity:1;',
      '}',
      '.related-card-body{',
      '  padding:20px;',
      '  flex:1;',
      '  display:flex;',
      '  flex-direction:column;',
      '  gap:8px;',
      '}',
      '.related-tag{',
      '  font-size:10px;',
      '  font-weight:600;',
      '  letter-spacing:0.08em;',
      '  text-transform:uppercase;',
      '  color:var(--text-tertiary,#aeaeb2);',
      '}',
      '.related-card-title{',
      '  font-size:15px;',
      '  font-weight:600;',
      '  color:var(--text-primary,var(--text-primary));',
      '  line-height:1.4;',
      '  letter-spacing:-0.01em;',
      '  flex:1;',
      '}',
      '.related-meta{',
      '  font-size:13px;',
      '  color:var(--accent,var(--accent));',
      '  font-weight:500;',
      '  margin-top:4px;',
      '}',

      /* ── Article actions row (PDF + LinkedIn share) ── */
      '.article-actions-wrap{',
      '  margin-top:20px;',
      '  display:flex;',
      '  gap:10px;',
      '  flex-wrap:wrap;',
      '  align-items:center;',
      '}',

      /* PDF button */
      '.pdf-btn{',
      '  display:inline-flex;',
      '  align-items:center;',
      '  gap:7px;',
      '  padding:9px 20px;',
      '  border-radius:980px;',
      '  border:1.5px solid rgba(0,113,227,0.35);',
      '  background:color-mix(in srgb, var(--accent) 8%, transparent);',
      '  font-size:13px;',
      '  font-weight:600;',
      '  color:var(--accent);',
      '  cursor:pointer;',
      '  font-family:inherit;',
      '  transition:all 0.2s;',
      '  letter-spacing:-0.01em;',
      '}',
      '.pdf-btn:hover{',
      '  border-color:var(--accent);',
      '  background:rgba(0,113,227,0.12);',
      '  transform:translateY(-1px);',
      '  box-shadow:0 4px 14px rgba(0,113,227,0.2);',
      '}',
      ':root[data-theme="dark"] .pdf-btn{',
      '  color:var(--accent);',
      '  border-color:rgba(41,151,255,0.35);',
      '  background:rgba(41,151,255,0.08);',
      '}',
      ':root[data-theme="dark"] .pdf-btn:hover{',
      '  border-color:var(--accent);',
      '  background:rgba(41,151,255,0.15);',
      '}',

      /* LinkedIn share button */
      '.share-btn-li{',
      '  display:inline-flex;',
      '  align-items:center;',
      '  gap:7px;',
      '  padding:9px 20px;',
      '  border-radius:980px;',
      '  border:1.5px solid rgba(0,119,181,0.35);',
      '  background:color-mix(in srgb, #005f92 10%, transparent);',
      '  font-size:13px;',
      '  font-weight:600;',
      '  color:#005f92;',
      '  cursor:pointer;',
      '  font-family:inherit;',
      '  text-decoration:none;',
      '  transition:all 0.2s;',
      '  letter-spacing:-0.01em;',
      '}',
      '.share-btn-li:hover{',
      '  border-color:#005f92;',
      '  background:rgba(0,119,181,0.12);',
      '  transform:translateY(-1px);',
      '  box-shadow:0 4px 14px rgba(0,119,181,0.2);',
      '}',
      ':root[data-theme="dark"] .share-btn-li{',
      '  color:#70b5d9;',
      '  border-color:rgba(112,181,217,0.35);',
      '  background:rgba(112,181,217,0.08);',
      '}',
      ':root[data-theme="dark"] .share-btn-li:hover{',
      '  border-color:#70b5d9;',
      '  background:rgba(112,181,217,0.15);',
      '}',

      /* ── Back-to-top button ── */
      '#back-to-top{',
      '  position:fixed;',
      '  bottom:calc(var(--dock-h, 0px) + 1rem);',
      '  left:50%;',
      '  transform:translateX(-50%) translateY(10px);',
      '  width:44px;',
      '  height:44px;',
      '  border-radius:50%;',
      '  background:var(--bg-3,#fff);',
      '  border:1.5px solid var(--border,rgba(0,0,0,0.1));',
      '  box-shadow:0 4px 20px rgba(0,0,0,0.12),0 1px 4px rgba(0,0,0,0.06);',
      '  color:var(--text-primary,var(--text-primary));',
      '  cursor:pointer;',
      '  display:flex;',
      '  align-items:center;',
      '  justify-content:center;',
      '  z-index:9998;',
      '  opacity:0;',
      '  pointer-events:none;',
      '  transition:opacity 0.25s ease, transform 0.25s ease, box-shadow 0.2s ease;',
      '}',
      '#back-to-top:hover{',
      '  box-shadow:0 8px 28px rgba(0,0,0,0.18);',
      '  transform:translateX(-50%) translateY(-2px) !important;',
      '}',
      ':root[data-theme="dark"] #back-to-top{ box-shadow:0 4px 20px rgba(0,0,0,0.4); }',
      '@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]) #back-to-top{ box-shadow:0 4px 20px rgba(0,0,0,0.4); } }',

      /* ── Table of Contents (collapsible, all screen sizes) ── */
      '#article-toc{ display:none; }',   /* desktop sidebar disabled */
      '.toc-list{',
      '  list-style:none;',
      '  padding:0;',
      '  margin:0;',
      '  display:flex;',
      '  flex-direction:column;',
      '  gap:2px;',
      '}',
      '.toc-list a{',
      '  display:flex;',
      '  align-items:baseline;',
      '  gap:8px;',
      '  padding:6px 8px;',
      '  border-radius:8px;',
      '  font-size:13px;',
      '  line-height:1.4;',
      '  color:var(--text-secondary,var(--text-secondary));',
      '  text-decoration:none;',
      '  transition:background 0.15s, color 0.15s;',
      '}',
      '.toc-list a:hover{',
      '  background:var(--bg-4,#ededf0);',
      '  color:var(--text-primary,var(--text-primary));',
      '}',
      '.toc-list a.active{',
      '  background:rgba(0,113,227,0.08);',
      '  color:var(--accent,var(--accent));',
      '  font-weight:600;',
      '}',
      '.toc-num{',
      '  font-size:11px;',
      '  font-weight:700;',
      '  color:var(--accent,var(--accent));',
      '  min-width:16px;',
      '  flex-shrink:0;',
      '}',
      /* Collapsible TOC — always visible */
      '#article-toc-mobile{',
      '  margin-bottom:2rem;',
      '  border:1px solid var(--border,rgba(0,0,0,0.08));',
      '  border-radius:14px;',
      '  overflow:hidden;',
      '}',
      '.toc-mobile-toggle{',
      '  width:100%;',
      '  display:flex;',
      '  align-items:center;',
      '  gap:8px;',
      '  padding:14px 16px;',
      '  background:var(--bg-2,var(--bg-2));',
      '  border:none;',
      '  color:var(--text-primary,var(--text-primary));',
      '  font-size:13px;',
      '  font-weight:600;',
      '  font-family:inherit;',
      '  cursor:pointer;',
      '  text-align:start;',
      '}',
      '.toc-chevron{ margin-inline-start:auto; transition:transform 0.2s; }',
      '#article-toc-mobile.open .toc-chevron{ transform:rotate(180deg); }',
      '.toc-mobile-list{',
      '  display:none;',
      '  padding:8px 12px 12px;',
      '  background:var(--bg-2,var(--bg-2));',
      '  border-top:1px solid var(--border,rgba(0,0,0,0.06));',
      '}',
      '#article-toc-mobile.open .toc-mobile-list{ display:flex; }',

      /* ── Inline CTA ── */
      '.inline-cta{',
      '  display:flex;',
      '  align-items:flex-start;',
      '  gap:16px;',
      '  background:rgba(0,113,227,0.05);',
      '  border:1px solid rgba(0,113,227,0.15);',
      '  border-inline-start:4px solid var(--accent,var(--accent));',
      '  border-start-start-radius:0; border-end-start-radius:0; border-start-end-radius:14px; border-end-end-radius:14px;',
      '  padding:20px 24px;',
      '  margin:2.5rem 0;',
      '}',
      ':root[data-theme="dark"] .inline-cta{',
      '  background:rgba(41,151,255,0.06);',
      '  border-color:rgba(41,151,255,0.18);',
      '  border-inline-start-color:var(--accent);',
      '}',
      '.inline-cta-icon{ color:var(--accent,var(--accent)); flex-shrink:0; display:flex; align-items:center; }',
      '.inline-cta-icon svg{ width:22px; height:22px; }',
      '.inline-cta-title{',
      '  font-size:15px;',
      '  font-weight:700;',
      '  color:var(--text-primary,var(--text-primary));',
      '  margin-bottom:6px;',
      '  letter-spacing:-0.01em;',
      '}',
      '.inline-cta-text{',
      '  font-size:14px;',
      '  color:var(--text-secondary,var(--text-secondary));',
      '  line-height:1.6;',
      '  margin-bottom:14px;',
      '}',
      '.inline-cta-btn{',
      '  display:inline-flex;',
      '  align-items:center;',
      '  gap:6px;',
      '  padding:9px 20px;',
      '  background:var(--accent,var(--accent));',
      '  color:var(--on-accent,#fff) !important;',
      '  border-radius:980px;',
      '  font-size:13px;',
      '  font-weight:600;',
      '  text-decoration:none;',
      '  transition:background 0.2s;',
      '}',
      '.inline-cta-btn:hover{ background:var(--accent); }',

      /* ── Copy buttons ── */
      '.copy-btn{',
      '  display:inline-flex;',
      '  align-items:center;',
      '  justify-content:center;',
      '  width:22px;',
      '  height:22px;',
      '  border-radius:6px;',
      '  border:1px solid var(--border,rgba(0,0,0,0.1));',
      '  background:var(--bg-3,#fff);',
      '  color:var(--text-tertiary,var(--text-tertiary));',
      '  cursor:pointer;',
      '  font-size:11px;',
      '  opacity:0;',
      '  margin-inline-start:8px;',
      '  transition:opacity 0.15s, background 0.15s, color 0.15s;',
      '  vertical-align:middle;',
      '  flex-shrink:0;',
      '}',
      'li:hover .copy-btn{ opacity:1; }',
      '.copy-btn.copied{',
      '  background:rgba(52,199,89,0.1);',
      '  border-color:rgba(52,199,89,0.4);',
      '  color:#34c759;',
      '  opacity:1;',
      '}',

      /* ── Responsive ── */
      '@media(max-width:768px){',
      '  .related-grid{ grid-template-columns:1fr; gap:12px; }',
      '  .related-articles-section{ padding:48px 20px 60px; }',
      '  .related-thumb{ height:110px; }',
      '  .pdf-btn,.share-btn-li{ padding:8px 16px; font-size:12px; }',
      '  .inline-cta{ flex-direction:column; gap:10px; padding:16px; }',
      '}',

      /* ── Section rail (desktop) ── */
      '.ar-rail{',
      '  position:fixed; top:54px; bottom:0; inset-inline-start:0; width:206px;',
      '  padding:26px 14px 26px 22px; z-index:60; display:none;',
      '  border-inline-end:1px solid var(--border); background:var(--bg-2);',
      '  overflow:hidden; font-family:var(--font-mono);',
      '}',
      '@media(min-width:1440px){ .ar-rail{ display:block; } }',
      '.ar-head{ display:flex; align-items:baseline; gap:3px; margin-bottom:16px; }',
      '.ar-head b{ font-family:var(--font-display); font-weight:800; font-size:26px;',
      '  letter-spacing:-.03em; color:var(--text-primary); font-variant-numeric:tabular-nums; }',
      '.ar-head span{ font-size:11px; color:var(--text-tertiary); }',
      '.ar-scale{ position:absolute; inset-inline-start:22px; top:78px; bottom:26px; width:2px;',
      '  background:var(--border); }',
      '.ar-fill{ position:absolute; inset-inline-start:0; top:0; width:2px; height:0;',
      '  background:var(--fire); }',
      '.ar-datum{ position:absolute; inset-inline-start:-4px; top:0; width:10px; height:1px;',
      '  background:var(--fire); box-shadow:0 0 0 2px var(--bg-2); }',
      '.ar-list{ position:absolute; inset-inline-start:22px; top:78px; bottom:26px;',
      '  inset-inline-end:14px; list-style:none; margin:0; padding:0; }',
      '.ar-list li{ position:absolute; inset-inline-start:14px;',
      '  max-width:150px; }',
      '.ar-list a{ display:flex; gap:7px; align-items:baseline; text-decoration:none;',
      '  color:var(--text-tertiary); transition:color .18s; }',
      '.ar-list a:hover{ color:var(--text-primary); }',
      '.ar-n{ font-size:9px; letter-spacing:.1em; flex-shrink:0; }',
      '.ar-t{ font-size:10.5px; line-height:1.35; letter-spacing:.01em;',
      '  display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }',
      '.ar-list li.on a{ color:var(--fire); }',
      '.ar-list li.on .ar-n{ color:var(--fire); }',
      '@media(min-width:1440px){ html.has-ar-rail #read-progress-bar{ display:none; } }',
      '@media(min-width:1440px){ html.has-ar-rail #article-toc-mobile{ display:none; } }',
      '@media(min-width:769px) and (max-width:1024px){',
      '  .related-grid{ grid-template-columns:repeat(2,1fr); }',
      '}'

    ].join('\n');
    document.head.appendChild(style);
  }

  /* ─────────────────────────────────────────────────────────────
     10.  TABLE OF CONTENTS
     ───────────────────────────────────────────────────────────── */
  function buildTOC() {
    var body = document.querySelector('.article-body');
    if (!body) return;
    var headings = body.querySelectorAll('h2');
    if (headings.length < 3) return;

    // Assign IDs to headings
    var items = [];
    headings.forEach(function (h, i) {
      if (!h.id) h.id = 'section-' + (i + 1);
      items.push({ id: h.id, text: h.textContent.trim() });
    });

    var listHTML = items.map(function (item, i) {
      return '<li><a href="#' + item.id + '" data-toc-id="' + item.id + '">' +
               '<span class="toc-num">' + (i + 1) + '</span>' +
               '<span class="toc-text">' + item.text + '</span>' +
             '</a></li>';
    }).join('');

    // Collapsible TOC at top of article (all screen sizes)
    var mobileToc = document.createElement('nav');
    mobileToc.id = 'article-toc-mobile';
    mobileToc.setAttribute('aria-label', isAr() ? 'أقسام المقالة' : 'Article sections');
    mobileToc.innerHTML =
      '<button class="toc-mobile-toggle" aria-expanded="false" ' +
        'onclick="var o=this.parentElement.classList.toggle(\'open\');this.setAttribute(\'aria-expanded\',o)">' +
        '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>' +
        (isAr() ? ' المحتويات' : ' Table of Contents') +
        '<svg class="toc-chevron" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><polyline points="6 9 12 15 18 9"/></svg>' +
      '</button>' +
      '<ol class="toc-list toc-mobile-list">' + listHTML + '</ol>';
    body.insertBefore(mobileToc, body.firstChild);

    // Highlight active section on scroll
    var allTocLinks = document.querySelectorAll('[data-toc-id]');
    window.addEventListener('scroll', function () {
      var scrollY = window.pageYOffset + 140;
      var activeId = null;
      headings.forEach(function (h) {
        if (h.offsetTop <= scrollY) activeId = h.id;
      });
      allTocLinks.forEach(function (a) {
        a.classList.toggle('active', a.getAttribute('data-toc-id') === activeId);
      });
    }, { passive: true });
  }

  /* ─────────────────────────────────────────────────────────────
     11.  INLINE CONSULTATION CTA
     ───────────────────────────────────────────────────────────── */
  function injectInlineCTA() {
    var body = document.querySelector('.article-body');
    if (!body) return;
    var headings = body.querySelectorAll('h2');
    if (headings.length < 2) return;

    // Insert before the 3rd heading (or last if fewer)
    var targetIdx = Math.min(2, headings.length - 1);
    var target = headings[targetIdx];

    var cta = document.createElement('div');
    cta.className = 'inline-cta';
    cta.innerHTML =
      '<div class="inline-cta-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.5 8.5 0 0 1-12.5 7.5L3 21l2-5.5A8.5 8.5 0 1 1 21 11.5z"/></svg></div>' +
      '<div class="inline-cta-body">' +
        '<div class="inline-cta-title">' + (isAr() ? 'تحتاج إلى رأي متخصص في هذا؟' : 'Need expert input on this?') + '</div>' +
        '<div class="inline-cta-text">' + (isAr() ? 'أعمل مع الفرق الهندسية في التصميم الهيدروليكي وتحليل المطرقة المائية ومشاريع التحلية بالتناضح العكسي، ويسعدني مراجعة تصميمك أو الإجابة عن أسئلتك.' : 'I work with engineering teams on hydraulic design, surge analysis, and SWRO projects. Happy to review your design or answer specific questions.') + '</div>' +
        '<a href="#" class="inline-cta-btn" ' +
          'onclick="if(typeof Calendly!==\'undefined\'){Calendly.initPopupWidget({url:\'https://calendly.com/mohamed-abokhatwa/30min\'});}else{window.open(\'https://calendly.com/mohamed-abokhatwa/30min\',\'_blank\');}' +
          'if(window.gtag)gtag(\'event\',\'consultation_click\',{source:\'inline_cta\',page_path:window.location.pathname});return false;">' +
          (isAr() ? 'احجز استشارة مجانية' : 'Book a Free Consultation') +
        '</a>' +
      '</div>';

    target.parentNode.insertBefore(cta, target);
  }

  /* ─────────────────────────────────────────────────────────────
     12.  COPY BUTTONS on list items
     ───────────────────────────────────────────────────────────── */
  function initCopyButtons() {
    var body = document.querySelector('.article-body');
    if (!body) return;
    if (!navigator.clipboard) return;

    var items = body.querySelectorAll('li');
    items.forEach(function (li) {
      var btn = document.createElement('button');
      btn.className = 'copy-btn';
      btn.setAttribute('aria-label', 'Copy');
      btn.title = 'Copy to clipboard';
      btn.innerHTML = '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1"/></svg>';
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        e.preventDefault();
        // Get text without the copy button's own text
        var text = Array.from(li.childNodes)
          .filter(function (n) { return n !== btn; })
          .map(function (n) { return n.textContent; })
          .join('').trim();
        navigator.clipboard.writeText(text).then(function () {
          btn.innerHTML = '✓';
          btn.classList.add('copied');
          setTimeout(function () {
            btn.innerHTML = '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012 2v1"/></svg>';
            btn.classList.remove('copied');
          }, 1800);
        }).catch(function () {});
      });
      li.appendChild(btn);
    });
  }


  /* ─────────────────────────────────────────────────────────────
     11b. SECTION RAIL  —  the article as a measured drawing.
     The homepage rail is a section through a tower; here the same
     survey language is applied to the document itself: a scale down
     the gutter, one tick per section at its true position, a datum
     that tracks the reader, and depth read as percent of the piece.
     Desktop only, and only where the article has enough structure.
     ───────────────────────────────────────────────────────────── */
  function initSectionRail() {
    var body = document.querySelector('.article-body');
    if (!body) return;
    var heads = [].slice.call(body.querySelectorAll('h2'));
    if (heads.length < 3) return;
    if (window.matchMedia('(max-width:1439px)').matches) return;

    heads.forEach(function (h, i) { if (!h.id) h.id = 'section-' + (i + 1); });

    var rail = document.createElement('nav');
    rail.className = 'ar-rail';
    rail.setAttribute('aria-label', isAr() ? 'أقسام المقالة' : 'Article sections');
    rail.innerHTML =
      '<div class="ar-head"><b id="ar-pct">0</b><span>%</span></div>' +
      '<div class="ar-scale"><div class="ar-fill" id="ar-fill"></div>' +
      '<div class="ar-datum" id="ar-datum"></div></div>' +
      '<ol class="ar-list" id="ar-list"></ol>';
    document.body.appendChild(rail);

    var list = rail.querySelector('#ar-list');
    var fill = rail.querySelector('#ar-fill');
    var datum = rail.querySelector('#ar-datum');
    var pctEl = rail.querySelector('#ar-pct');

    var items = heads.map(function (h, i) {
      var li = document.createElement('li');
      var n = ('0' + (i + 1)).slice(-2);
      li.innerHTML = '<a href="#' + h.id + '"><span class="ar-n">' + n + '</span>' +
                     '<span class="ar-t">' + h.textContent.trim() + '</span></a>';
      list.appendChild(li);
      return { h: h, li: li };
    });

    function span() {
      return Math.max(1, (document.body.scrollHeight || 1) - window.innerHeight);
    }
    function place() {
      var total = document.body.scrollHeight || 1;
      var h = rail.clientHeight - 104;            /* the scale's own height */
      if (h < 60) h = 60;
      /* measure first: labels are one or two lines depending on the title */
      var hs = items.map(function (it) { return Math.max(16, it.li.offsetHeight); });
      var pos = items.map(function (it) {
        var top = it.h.getBoundingClientRect().top + window.pageYOffset;
        return Math.min(0.985, top / total) * h;
      });
      var GAP = 5;                                 /* clear air between labels */
      for (var i = 1; i < pos.length; i++) {
        var floorPos = pos[i - 1] + hs[i - 1] + GAP;
        if (pos[i] < floorPos) pos[i] = floorPos;
      }
      var over = (pos[pos.length - 1] + hs[hs.length - 1]) - h;
      if (over > 0) {                              /* ran off the bottom: settle upward */
        for (var j = pos.length - 1; j >= 0 && over > 0; j--) {
          var room = j > 0 ? (pos[j] - (pos[j - 1] + hs[j - 1] + GAP)) : pos[j];
          var take = Math.min(over, Math.max(0, room));
          pos[j] -= take;
          over -= take;
        }
      }
      items.forEach(function (it, i) { it.li.style.top = Math.max(0, pos[i]) + 'px'; });
    }

    var raf = 0;
    function paint() {
      raf = 0;
      var pct = Math.max(0, Math.min(100, (window.pageYOffset / span()) * 100));
      fill.style.height = pct + '%';
      datum.style.top = pct + '%';
      pctEl.textContent = pct.toFixed(0);
      var y = window.pageYOffset + window.innerHeight * 0.28, active = -1;
      for (var i = 0; i < items.length; i++) {
        if (items[i].h.getBoundingClientRect().top + window.pageYOffset <= y) active = i;
      }
      items.forEach(function (it, i) { it.li.classList.toggle('on', i === active); });
    }
    function tick() { if (!raf) raf = requestAnimationFrame(paint); }

    window.addEventListener('scroll', tick, { passive: true });
    window.addEventListener('resize', function () { place(); tick(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { place(); tick(); });
    window.addEventListener('load', function () { place(); tick(); });
    place(); tick();
    document.documentElement.classList.add('has-ar-rail');
  }


  /* ─────────────────────────────────────────────────────────────
     12b. TABLES ON SMALL SCREENS
     Every table scrolls inside its own box, its caption sits above the
     box (so it wraps to the screen instead of scrolling away), columns
     keep a readable minimum width instead of being squeezed into tall
     strips, and a hint appears when there are columns off-screen.
     ───────────────────────────────────────────────────────────── */

  /* Run it in SurgeSpace: copy the exercise script */
  function initSurgeSpaceBoxes() {
    document.querySelectorAll('.ss-run .ss-copy').forEach(function (b) {
      b.addEventListener('click', function () {
        var code = b.closest('.ss-code').querySelector('code');
        if (!code || !navigator.clipboard) return;
        navigator.clipboard.writeText(code.textContent).then(function () {
          var t = b.textContent; b.textContent = 'Copied';
          setTimeout(function () { b.textContent = t; }, 1800);
        }).catch(function () {});
      });
    });
  }

  function initTables() {
    var tables = document.querySelectorAll('.article-body table, .hb-body table');
    if (!tables.length) return;
    var css = document.createElement('style');
    css.textContent = [
      '.article-body table,.hb-body table{display:table!important;max-width:none!important;overflow:visible!important;}',
      '.tbl-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:24px 0;max-width:100%;}',
      '.tbl-cap{font-size:13px;line-height:1.55;color:var(--text-tertiary);margin:26px 0 8px;}',
      '.tbl-cap + .tbl-wrap{margin-top:0;}',
      '.tbl-sr{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0;}',
      '.tbl-hint{display:none;font-family:var(--font-mono,monospace);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--text-tertiary);margin:-16px 0 22px;}',
      '.tbl-hint.on{display:block;}',
      '@media (max-width:760px){',
      '  .tbl-wrap>table{min-width:var(--tmin,100%);}',
      '  .tbl-wrap th{letter-spacing:.05em;padding:9px 10px;line-height:1.35;}',
      '  .tbl-wrap td{padding:9px 10px;font-size:13.5px;line-height:1.5;}',
      '}'
    ].join('\n');
    document.head.appendChild(css);
    Array.prototype.forEach.call(tables, function (t) {
      var wrap = t.parentElement;
      if (!wrap.classList.contains('tbl-wrap')) {
        wrap = document.createElement('div');
        wrap.className = 'tbl-wrap';
        t.parentNode.insertBefore(wrap, t);
        wrap.appendChild(t);
      }
      var cap = t.querySelector('caption');
      if (cap && cap.textContent.trim()) {
        var p = document.createElement('p');
        p.className = 'tbl-cap';
        p.setAttribute('aria-hidden', 'true');
        p.innerHTML = cap.innerHTML;
        wrap.parentNode.insertBefore(p, wrap);
        cap.classList.add('tbl-sr');
      }
      /* narrow screens: give each column a width that suits its text, so long-text
         columns do not collapse into very tall cells (wide tables then scroll) */
      var widths = [], rows = t.rows;
      for (var r = 0; r < rows.length; r++) {
        var c = 0;
        for (var k = 0; k < rows[r].cells.length; k++) {
          var cell = rows[r].cells[k], span = cell.colSpan || 1;
          if (span === 1) {
            var len = cell.textContent.replace(/\s+/g, ' ').trim().length;
            widths[c] = widths[c] || [];
            widths[c].push(len);
          }
          c += span;
        }
      }
      var minW = 0;
      for (var j = 0; j < widths.length; j++) {
        var a = widths[j] || [0], avg = 0;
        for (var q = 0; q < a.length; q++) avg += a[q];
        avg /= a.length;
        minW += Math.min(260, Math.max(96, avg * 4.2));
      }
      wrap.style.setProperty('--tmin', Math.round(minW) + 'px');
      var hint = document.createElement('div');
      hint.className = 'tbl-hint';
      hint.textContent = document.documentElement.lang === 'ar' ? 'اسحب لرؤية بقية الأعمدة' : 'Swipe sideways to see all columns';
      wrap.parentNode.insertBefore(hint, wrap.nextSibling);
      var check = function () {
        var more = wrap.scrollWidth > wrap.clientWidth + 2;
        var end = Math.abs(wrap.scrollLeft) + wrap.clientWidth >= wrap.scrollWidth - 2;
        hint.classList.toggle('on', more && !end);
      };
      wrap.addEventListener('scroll', check, { passive: true });
      window.addEventListener('resize', check);
      check();
    });
  }


  /* ─────────────────────────────────────────────────────────────
     12c. PLANET OF ENGINEERS: a quiet strip before the references
     ───────────────────────────────────────────────────────────── */
  function injectAppStrip() {
    var body = document.querySelector('.article-body');
    if (!body || document.querySelector('.poe-strip')) return;
    var ar = (document.documentElement.getAttribute('lang') || '').indexOf('ar') === 0;
    var css = document.createElement('style');
    css.textContent = [
      '.poe-strip{display:flex;gap:16px;align-items:center;margin:36px 0 28px;padding:16px 18px;border:1px solid var(--border);border-radius:3px;background:var(--bg-2);}',
      '.poe-strip img{width:56px;height:56px;border-radius:12px;flex:0 0 auto;border:1px solid var(--border);}',
      '.poe-strip .poe-t{font-weight:600;color:var(--text-primary);font-size:15px;margin:0 0 2px;}',
      '.poe-strip .poe-d{color:var(--text-secondary);font-size:14px;line-height:1.55;margin:0 0 8px;}',
      '.poe-strip .poe-a{display:flex;gap:14px;flex-wrap:wrap;font-size:13.5px;}',
      '.poe-strip .poe-a a{color:var(--accent);font-weight:600;text-decoration:none;}',
      '.poe-strip .poe-a a:hover{text-decoration:underline;}',
      '.poe-strip .poe-a span{color:var(--text-tertiary);}',
      '@media (max-width:520px){.poe-strip{align-items:flex-start;}.poe-strip img{width:44px;height:44px;}}',
      '@media print{.poe-strip{display:none;}}',
      '.calc-strip{margin:28px 0 18px;padding:16px 18px;border:1px solid var(--border);border-radius:3px;background:var(--bg-2);}',
      '.calc-strip-t{font-weight:600;color:var(--text-primary);font-size:15px;margin:0 0 8px;}',
      '.calc-strip ul{margin:0 0 10px;padding-inline-start:18px;columns:2;column-gap:24px;}',
      '.calc-strip li{margin:0 0 5px;break-inside:avoid;font-size:14.5px;}',
      '.calc-strip a{color:var(--accent);text-decoration:none;}',
      '.calc-strip a:hover{text-decoration:underline;}',
      '.calc-strip-all{font-size:13.5px;font-weight:600;}',
      '.next-topic{display:block;margin:18px 0;padding:16px 18px;border:1px solid var(--border);border-inline-start:3px solid var(--accent);border-radius:3px;text-decoration:none;background:var(--sheet,var(--bg-2));}',
      '.next-topic span{display:block;font-family:var(--font-mono);font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--text-tertiary);margin-bottom:5px;}',
      '.next-topic b{display:block;color:var(--text-primary);font-size:16px;line-height:1.4;}',
      '.next-topic i{display:block;font-style:normal;color:var(--accent);font-size:13.5px;margin-top:6px;font-weight:600;}',
      '.next-topic:hover b{text-decoration:underline;}',
      '.inline-signup{margin:34px 0;padding:20px 20px 16px;border:1px solid var(--border);border-radius:3px;background:var(--bg-2);}',
      '.inline-signup .is-t{font-weight:600;color:var(--text-primary);font-size:16px;margin:0 0 4px;}',
      '.inline-signup .is-d{color:var(--text-secondary);font-size:14.5px;line-height:1.55;margin:0 0 12px;}',
      '.inline-signup .is-f{display:flex;gap:10px;flex-wrap:wrap;margin:0;}',
      '.inline-signup input[type=email]{flex:1 1 220px;min-width:0;padding:11px 14px;border-radius:3px;border:1px solid var(--border);background:var(--bg-3,var(--bg));color:var(--text-primary);font:inherit;font-size:15px;}',
      '.inline-signup .is-m{font-size:12.5px;color:var(--text-tertiary);margin:10px 0 0;}',
      '.inline-signup .is-m.is-err{color:var(--danger,#c0392b);}',
      '@media (max-width:600px){.calc-strip ul{columns:1;}}',
      '@media print{.calc-strip,.next-topic,.inline-signup{display:none;}}'
    ].join('\n');
    document.head.appendChild(css);
    var el = document.createElement('aside');
    el.className = 'poe-strip';
    el.setAttribute('aria-label', ar ? 'تطبيق كوكب المهندسين' : 'Planet of Engineers app');
    el.innerHTML =
      '<img src="/img/apps/planet-of-engineers.webp" alt="" width="56" height="56" loading="lazy">' +
      '<div><p class="poe-t">' + (ar ? 'كوكب المهندسين: التطبيق' : 'Planet of Engineers, the app') + '</p>' +
      '<p class="poe-d">' + (ar
        ? '٥٩ حاسبة هندسية تعمل دون إنترنت، وإجابات من مهندسين في الموقع، ورواتب حقيقية، ومساحة للطلاب. مجاني وبلا إعلانات.'
        : '59 engineering calculators that work offline, answers from engineers on site, real salary data and a campus for students. Free, no ads.') + '</p>' +
      '<p class="poe-a"><a href="https://apps.apple.com/app/id6831519575" target="_blank" rel="noopener">' +
        (ar ? 'حمّله من App Store' : 'Download on the App Store') + '</a>' +
      '<a href="https://play.google.com/store/apps/details?id=com.abokhatwa.planetofengineers" target="_blank" rel="noopener">' +
        (ar ? 'حمّله من Google Play' : 'Get it on Google Play') + '</a>' +
      '<a href="/planet-of-engineers/" target="_blank" rel="noopener">' + (ar ? 'عن التطبيق' : 'About the app') + '</a></p></div>';
    var refs = body.querySelector('#refs') || body.querySelector('h2[id*="ref"]');
    if (refs) refs.parentNode.insertBefore(el, refs);
    else body.appendChild(el);
  }

  /* ─────────────────────────────────────────────────────────────
     13.  INIT
     ───────────────────────────────────────────────────────────── */
  /* ─────────────────────────────────────────────────────────────
     CALCULATORS FOR THIS ARTICLE, NEXT IN TOPIC, INLINE SIGN-UP
     CALC_PAGES is written by scripts/gen_calc_pages.py: do not edit by hand.
     ───────────────────────────────────────────────────────────── */
  /* AR_PAGES:START */
  /* Arabic translations (url, title, tag), and the Arabic title of every article
     for related cards on Arabic pages. Written by scripts/build_ar.py. */
  var AR_PAGES = {"hammer-transient-simulation-workflow.html": {"url": "hammer-transient-simulation-workflow-ar.html", "title": "نمذجة المطرقة المائية في Bentley HAMMER: سير عمل خطوة بخطوة لمحاكاة الجريان العابر", "tag": "تحليل الجريان العابر · Bentley HAMMER · توقف المضخة"}, "non-revenue-water-leakage.html": {"url": "non-revenue-water-leakage-ar.html", "title": "المياه غير محقّقة الإيراد (NRW): موازنة المياه ومؤشّر ILI والمستوى الاقتصادي للتسرّب", "tag": "المياه غير محقّقة الإيراد · موازنة المياه · ILI · المستوى الاقتصادي للتسرّب"}, "surge-vessel.html": {"url": "surge-vessel-ar.html", "title": "تحديد حجم خزان الحماية الهيدروهوائي في خطوط نقل المياه", "tag": "تحليل المطرقة المائية · التصميم الهيدروليكي"}, "water-hammer-control-valve.html": {"url": "water-hammer-control-valve-ar.html", "title": "تأثير زمن إغلاق صمام التحكم على شدة المطرقة المائية", "tag": "تحليل الجريان العابر · المطرقة المائية · Bentley HAMMER"}};
  var AR_TITLES = {"above-ground-pipeline-design.html":"دليل هندسي: التصميم الإنشائي لخطوط المياه فوق الأرض",
    "air-admission-networks.html":"صمامات الهواء على خط ضخ صاعد: خطة AWWA M51 مختبرة بتحليل الطرق المائي",
    "air-valves-pipeline-safety.html":"صمامات الهواء: مجرد ملحقات أم درع الحماية الأول لخط الأنابيب؟",
    "atrium-smoke-control-tall-buildings.html":"التحكم في الدخان بالأفنية الداخلية في المباني الشاهقة: زمن الامتلاء وسحب الهواء وهواء التعويض",
    "basement-dewatering-drainage-tall-buildings.html":"نزح المياه الجوفية وصرف الأقبية العميقة في المباني فائقة الارتفاع: التدفق والطفو والمضخات الحرجة",
    "bms-controls-architecture-tall-buildings.html":"أنظمة إدارة المباني والتحكم في المباني فائقة الارتفاع: عدد النقاط والشبكات الميدانية والتتبع",
    "booster-stations-series-surge.html":"محطات التقوية على التوالي: حين يصبح توقف محطة واحدة طرقاً مائياً في المحطتين",
    "boundary-conditions-reservoir-tank.html":"خزان ثابت أم خزان متغير المنسوب أم طلب: الطرف الأخير في نموذج الطرق المائي",
    "building-movement-mep-tall-buildings.html":"حركة المبنى وأنظمة الميكانيكا في المباني فائقة الارتفاع: التمدد الحراري وتقاصر الأعمدة وأحمال المثبتات",
    "car-park-ventilation-tall-buildings.html":"تهوية مواقف السيارات في قواعد الأبراج: تخفيف أول أكسيد الكربون والمراوح النفاثة ووضع الحريق",
    "carbon-steel-pipeline-cml.html":"مرجع التصميم الإنشائي: خطوط الأنابيب الفولاذية بالبطانة الأسمنتية (CML)",
    "cavitation-prvs-fcvs.html":"دليل تقني: إدارة ظاهرة التكهف في صمامات PRV و FCV",
    "check-valve-hammer.html":"انغلاق صمام عدم الرجوع بعنف: الخاصية الديناميكية من نموذج الطرق المائي إلى ورقة المواصفات",
    "chilled-water-diversity-megatall.html":"معامل التنوع في المياه المبرّدة للأبراج فائقة الارتفاع: الحمل الأقصى أم الحمل المتزامن، ولكل استخدام أم للبرج كله، وأي المعدات تستحقه",
    "chilled-water-pumps-tall-buildings.html":"مضخات المياه المبردة في المباني فائقة الارتفاع: الضغط الاستاتيكي مقابل الاحتكاك وتقسيم الضغط والمبادلات المتتالية والتحكم عند الأحمال الجزئية",
    "chiller-plant-design.html":"تصميم محطة التبريد (الشيلر): التكوينات ومشكلات التصميم ومشكلات التركيب والتنفيذ",
    "chlorine-swro-disinfection.html":"رحلة الكلور: علم التعقيم في محطات SWRO",
    "choosing-surge-protection.html":"اختيار الحماية من المطرقة المائية: خزان الضغط الهوائي أم الخزان أحادي الاتجاه أم صمام تخفيف الضغط أم الحدافة على خط الأنابيب نفسه",
    "column-separation-cavity-collapse.html":"انفصال العمود المائي وانهيار التجويف: لماذا تكون ذروة الطرق المائي مدى",
    "combination-air-valves.html":"معايير تصميم صمامات الهواء المركبة في خطوط النقل الطويلة",
    "control-valve-transients-hammer.html":"صمامات التحكم في التدفق وخفض الضغط في تحليل الطرق المائي: مثبتة أم فاعلة أم مغلقة",
    "cooling-load-modelling-tall-buildings.html":"حساب أحمال التبريد والنمذجة للمباني فائقة الارتفاع: نسبة الواجهة والإشعاع مع الارتفاع والتزامن",
    "cooling-towers-heat-rejection-tall-buildings.html":"أبراج التبريد وطرد الحرارة في المباني فائقة الارتفاع: الدائرة المفتوحة ودرجة البصيلة الرطبة وميزان المياه",
    "daf-swro-pretreatment.html":"التصميم التقني لوحدات DAF في محطات تحلية المياه الكبرى",
    "daily-operation-governing-hour.html":"الساعة الحاكمة: من نموذج التشغيل اليومي إلى تحليل الطرق المائي",
    "design-vs-reality.html":"التصميم مقابل الواقع: ما يعلمك إياه الميدان ولا يعلمك أي برنامج",
    "distribution-network-looped-branched.html":"تصميم شبكة التوزيع: الحلقات مقابل الأطراف الميتة",
    "district-cooling-ets-tall-buildings.html":"التبريد المركزي ومحطات نقل الطاقة للمباني فائقة الارتفاع: فرق الحرارة والاقتراب والعدادات",
    "domestic-hot-water-legionella-tall-buildings.html":"المياه الساخنة ومكافحة الليجيونيلا في المباني فائقة الارتفاع: نظام الحرارة والتدوير والتخزين",
    "domestic-water-tall-buildings.html":"إمداد المياه في المباني فائقة الارتفاع: الطلب وتقسيم الضغط وصمامات تخفيض الضغط وثمن الارتفاع",
    "drainage-stormwater-tall-buildings.html":"الصرف الصحي ومياه الأمطار في المباني الشاهقة: المواسير الرأسية والتهوية وأختام السيفونات والصرف السيفوني",
    "drawings-to-surge-model.html":"من المخططات إلى نموذج الطرق المائي: قراءة المقطع الطولي والتحقق من كل قيمة",
    "engineering-decisions.html":"القرارات الهندسية في ظل عدم اليقين: إطار عمل لمشاريع البنية التحتية",
    "envision-sustainability.html":"نظام تقييم Envision: دمج الاستدامة في تصميم البنية التحتية",
    "firefighting-tall-buildings.html":"مكافحة الحريق في المباني فائقة الارتفاع: المناطق الضغطية والأعمدة الرأسية وتأثير المدخنة والتحكم في الدخان",
    "fuel-oil-systems-tall-buildings.html":"أنظمة الوقود للمولدات ومضخات الحريق في المباني فائقة الارتفاع: التخزين والمواسير الصاعدة وجودة الوقود",
    "greywater-reuse-tall-buildings.html":"إعادة استخدام المياه الرمادية في المباني فائقة الارتفاع: مطابقة المصدر بالمصرف والمعالجة والشبكة المزدوجة",
    "hammer-transient-simulation-workflow.html":"نمذجة المطرقة المائية في Bentley HAMMER: دليل عملي خطوة بخطوة",
    "hammer-transient-tips.html":"نصائح لاستخدام HAMMER لفهم نتائج تحليل المطرقة المائية",
    "hdpe-pvc-viscoelastic-surge.html":"الطرق المائي في أنابيب البولي إيثيلين والبي في سي: سرعة الموجة والزحف وتخامد التذبذب",
    "hydraulic-mistakes.html":"الأخطاء الشائعة في النمذجة الهيدروليكية لشبكات نقل المياه",
    "hydropower-load-rejection-surge.html":"فصل الحمل في محطات الطاقة الكهرومائية: زمن غلق البوابات وضغط الأنبوب الضاغط وتجاوز السرعة وبئر التهدئة",
    "infrastructure-at-scale.html":"البنية التحتية على نطاق واسع: دروس من إدارة مشاريع أنابيب تجاوزت 400 كم",
    "kitchen-exhaust-grease-risers-tall-buildings.html":"شفط المطابخ ومواسير الشحوم الصاعدة في المباني الشاهقة: سرعة النقل والتخفيض وهواء التعويض",
    "least-cost-surge-protection-ga.html":"أقل تكلفة لحماية الطرق المائي: الخوارزمية الجينية في مواجهة المهندس",
    "looped-network-prv-transients.html":"الطرق المائي في شبكات التوزيع الحلقية: صمامات تخفيض الضغط والنهايات المغلقة والاستهلاك",
    "mechanical-floors-tall-buildings.html":"الطوابق الميكانيكية في المباني فائقة الارتفاع: التباعد وارتفاعات المناطق واقتصاديات المناور والتخطيط",
    "mega-swro-engineering.html":"هندسة الحجم: لماذا التصميم التقليدي لا يكفي لمحطات SWRO العملاقة",
    "mep-commissioning-tall-buildings.html":"اختبار وتشغيل الأنظمة الميكانيكية في المباني فائقة الارتفاع: التسليم المرحلي والاختبار المتكامل",
    "non-revenue-water-leakage.html":"المياه غير محقّقة الإيراد: موازنة المياه ومؤشّر ILI والمستوى الاقتصادي للتسرّب",
    "npsh-water-infrastructure.html":"دليل تقني: إتقان حساب NPSH في منظومات المياه",
    "nrw-monitoring-netbase-wms.html":"مراقبة المياه غير محقّقة الإيراد والتحكّم فيها باستخدام NETBASE WMS",
    "offshore-intake-design.html":"تصميم نقاط السحب البحري البعيدة: ستة مبادئ هندسية أساسية",
    "one-way-surge-tank-design.html":"خزانات التغذية أحادية الاتجاه عند نقطة تغيّر الميل: تقليص خزان الحماية من الطرق المائي بنحو الثلثين",
    "onshore-intake-design.html":"تصميم نقاط السحب الساحلية: من النظرية الهيدروليكية إلى التطبيق الميداني",
    "outdoor-air-ventilation-tall-buildings.html":"الهواء الخارجي والتهوية في المباني فائقة الارتفاع: ضغط الرياح ومواقع السحب واسترجاع الطاقة والفلترة",
    "parallel-series-pump-operation.html":"التشغيل على التوازي والتوالي وتدريج المضخات",
    "ph-management-swro.html":"إدارة pH: المفتاح الخفي لاستدامة محطات SWRO",
    "pipeline-filling-draining-restart-surge.html":"ملء خطوط النقل وتفريغها وإعادة تشغيلها: صدمة صمامات الهواء والهواء المحبوس والمعدلات الآمنة",
    "pools-wellness-mep-tall-buildings.html":"المسابح ومرافق الاستجمام في المباني فائقة الارتفاع: التبخر على الأسطح ومعدل الدوران والحمل الإنشائي",
    "potable-pump-station-anatomy.html":"تشريح محطة ضخ مياه شرب كبيرة",
    "pre-charge-pressure.html":"ضغط الشحن المسبق لخزان الحماية: كيف يغير رقم واحد كل شيء",
    "pressure-management-dma.html":"إدارة الضغط ومناطق القياس المنفصلة (DMA)",
    "prv-altitude-valve-fcv.html":"فهم صمامات PRV وصمامات المنسوب و FCV في منظومات نقل المياه",
    "pump-inertia-flywheel-surge.html":"القصور الذاتي للمضخة والحدّافة: متى تُغني الكتلة الدوّارة عن خزان الحماية من المطرقة المائية",
    "pump-life-cycle-cost.html":"تكلفة دورة الحياة وكفاءة الطاقة: أين تذهب الأموال فعلًا",
    "pump-start-stop-vfd-ramp-surge.html":"بدء تشغيل المضخات وإيقافها المتحكم به ومنحدرات مغيرات السرعة: ضبط التشغيل العادي من نموذج الطرق المائي",
    "pump-trip-data-inertia-specific-speed.html":"بيانات المضخة لتحليل توقفها: القصور الذاتي والسرعة النوعية والمنحنيات رباعية الأرباع",
    "px-energy-recovery.html":"تقنية PX: كيف غيّرت استعادة الطاقة اقتصاديات التحلية",
    "reading-pump-curves.html":"القراءة الصحيحة لمنحنيات المضخات من الشركة المصنّعة",
    "refrigerant-systems-tall-buildings.html":"أنظمة التبريد المباشر والـVRF في المباني فائقة الارتفاع: الغاز الوميضي وعودة الزيت وحد التركيز",
    "refuse-chutes-waste-tall-buildings.html":"مزالق النفايات وإدارة المخلفات في المباني فائقة الارتفاع: طاقة الارتطام والتحكم في الروائح والضوضاء",
    "ro-overdesign-paradox.html":"مفارقة الإفراط في التصميم: هل تضر هوامش الأمان محطة RO؟",
    "six-kilowatt-litre-water-energy-tall-buildings.html":"اللتر بستة كيلوواط: التكلفة الحقيقية للمياه حتى تصل إلى قمة برج خليجي",
    "stack-effect-tall-buildings.html":"تأثير المدخنة في المباني فائقة الارتفاع: المستوى المتعادل وقوى الأبواب وتقسيم المناور وثمن الطاقة",
    "steady-state-analysis.html":"التحليل الهيدروليكي للحالة المستقرة: الأساس قبل تحليل المطرقة المائية",
    "strategic-water-storage-sizing.html":"خزانات المياه الاستراتيجية: لماذا نخزّن، وكم نخزّن",
    "surge-analysis-risk.html":"مخاطر الطرق المائي في مرحلة الفكرة: أربعة أرقام وثلاثة تحليلات والقرارات التي تحددها",
    "surge-anticipating-valve-vs-relief.html":"صمام استباق الطرق أم صمام التنفيس: الحجم والتوقيت وأين يحمي كل منهما",
    "surge-envelope-pipe-pressure-limits.html":"قراءة غلاف الضغوط العابرة مقابل الحدود الحقيقية للأنبوب: PFA وPMA والتفريغ والكلال",
    "surge-model-field-validation.html":"التحقق من نموذج المطرقة المائية باختبار توقف مضخة ميدانياً: المسجلات وسرعة الموجة والمعايرة",
    "surge-model-time-step-convergence.html":"هل نتائج HAMMER صحيحة؟ الخطوة الزمنية وتعديل سرعة الموجة والتقارب ومدة التشغيل",
    "surge-relief-valve-sizing.html":"تحديد مقاس صمام تخفيف الضغط على خطوط الضخ: ما الذي يحميه صمام عند المضخة وما لا يحميه",
    "surge-scenarios-pump-stations.html":"سيناريوهات المطرقة المائية في محطات الضخ، وأيُّها يحكم التصميم",
    "surge-sensitivity-uncertainty.html":"الحساسية وعدم اليقين في تحليل المطرقة المائية: حصر النتيجة بدلاً من رقم واحد",
    "surge-study-report-review-checklist.html":"تقرير دراسة المطرقة المائية: ما يجب تسليمه وما يراجعه المراجِع",
    "surge-tank-differential-surge-tank.html":"خزانات التموج: العادي والمخنوق والتفاضلي، وتصميمها على التذبذب الكتلي",
    "surge-vessel-differential-orifice.html":"الفتحة التفاضلية: لماذا ينبغي أن يَفرغ خزان الحماية الهيدروهوائي بحرية ويمتلئ ببطء",
    "surge-vessel-type-selection.html":"مثانة أم غشاء أم هواء فوق الماء: اختيار نوع خزان الحماية من المطرقة المائية",
    "surge-vessel.html":"تحديد حجم خزان الحماية الهيدروهوائي في خطوط نقل المياه",
    "surgespace-vs-hammer-pump-trip.html":"توقف المضخة نفسه في SurgeSpace وفي HAMMER: الإعدادات والمصطلحات وما يجب أن يتطابق",
    "sustainability-in-design.html":"من الاستراتيجية إلى المواصفات: دمج الاستدامة في التصميم الهندسي",
    "sustainable-pump-selection.html":"اختيار المضخة المستدام: ما وراء نقطة التشغيل",
    "swro-hp-pump-trip-surge.html":"توقف وتشغيل مضخة الضغط العالي في محطات التحلية: معدل تغير الضغط على الأغشية وخط المياه المنتجة",
    "swro-pretreatment-dilemma.html":"مرجع تصميمي: المعضلة الاستراتيجية في المعالجة الأولية لـ SWRO، Lamella+PSF مقابل UF والأغشية الخزفية",
    "system-head-curve-operating-point.html":"منحنى النظام ونقطة تشغيل المضخة",
    "thermal-energy-storage-tall-buildings.html":"التخزين الحراري للمباني فائقة الارتفاع: الثلج مقابل الماء وتقليص الذروة والتعرفة التي تدفع الثمن",
    "top-hill-challenge.html":"إدارة تحدي النقطة الحرجة في خطوط نقل المياه",
    "tower-pumped-riser-surge.html":"صواعد الضخ في برج بارتفاع ١٠٠٦ م: توقف مضخات النقل وصمامات عدم الرجوع وأوعية الضغط",
    "transient-analysis-scada.html":"الطرق المائي ونظام سكادا: ماذا يسجل المؤرخ من توقف المضخة، والإنذار الذي يهم",
    "transient-forces-pipe-supports.html":"القوى العابرة على دعامات الأنابيب والأكواع: من نتائج HAMMER إلى أحمال يتحملها المنشأ",
    "transient-model-demands-network-detail.html":"الاستهلاكات والفروع والنهايات المغلقة في نموذج الطرق المائي: ما يجب أن يبقى عند تبسيط الشبكة",
    "valve-closure-gravity-main.html":"إغلاق المحبس على خط بالجاذبية: زمن الإغلاق الفعال والإغلاق على مرحلتين",
    "vertical-transportation-mep-tall-buildings.html":"المصاعد وأنظمة الميكانيكا في المباني فائقة الارتفاع: حرارة غرفة الماكينة وتأثير المكبس وتضغيط البئر",
    "vfd-myth-hydraulic-design.html":"أسطورة VFD: لماذا لا تُصلح محركات التردد المتغير ضعف التصميم الهيدروليكي؟",
    "vibration-noise-control-tall-buildings.html":"التحكم في الاهتزاز والضوضاء لأنظمة الميكانيكا في المباني فائقة الارتفاع: الانحراف الاستاتيكي والمسارات الجانبية",
    "wastewater-force-main-surge.html":"الطرق المائي في خطوط ضخ الصرف الصحي: أنابيب بلاستيكية وضغوط منخفضة وصمامات هواء للصرف وآلاف الدورات",
    "wastewater-pump-station-design.html":"تصميم محطات رفع مياه الصرف: الدفّاعات والبيارات وخطوط الطرد",
    "water-hammer-control-valve.html":"تأثير زمن إغلاق صمام التحكم على شدة المطرقة المائية",
    "water-treatment-building-systems.html":"معالجة المياه لأنظمة التكييف في المباني: ما يكلفه الاتساخ فعلًا والترشيح وعمر التآكل",
    "wave-speed-surge-analysis.html":"سرعة الموجة في تحليل المطرقة المائية: الرقم الذي يحدد ذروة الضغط ولا يكاد يغيّر خزان الحماية",
    "wet-well-vortex-design.html":"القاتل الصامت: تشكّل الدوامات والاضطراب الهيدروليكي في تصميم بئر السحب",
    "your-pipeline-air-valves.html":"خطك يتنفس: أين توضع صمامات الهواء وما مقاسها",
    "your-pipeline-materials.html":"خطك بمادة أخرى: الطرق المائي والقطر الداخلي وفاتورة الطاقة",
    "your-pipeline-part-flow.html":"خطك عند تدفق جزئي: خنق أم محرك متغير السرعة أم إيقاف وتشغيل؟",
    "your-pipeline-pressure-test.html":"خطك يوم الاختبار: المقاطع والضغوط والمياه المسموح بفقدها",
    "your-pipeline-pump-trip.html":"خطك بعد انقطاع الكهرباء: فحص الطرق المائي مكتوب لخطك أنت",
    "your-pipeline-steady-state.html":"خطك وهو يعمل: فحص الحالة المستقرة",
    "your-pipeline-thrust-blocks.html":"خطك ثابت في مكانه: قوة الدفع عند كل كوع",
    "your-pipeline-water-age.html":"خطك وهو متوقف: عمر المياه والكلور المتبقي"};
  /* AR_PAGES:END */

  /* CALC_PAGES:START */
  var CALC_PAGES = [{"slug": "pump-power-calculator", "title": "Pump Power Calculator", "cat": "pumps", "art": "pump-life-cycle-cost.html"},
    {"slug": "npsh-available-calculator", "title": "NPSH Available Calculator", "cat": "pumps", "art": "npsh-water-infrastructure.html"},
    {"slug": "system-head-curve-calculator", "title": "System Head Curve and Operating Point Calculator", "cat": "pumps", "art": "system-head-curve-operating-point.html"},
    {"slug": "pump-energy-cost-calculator", "title": "Pump Energy and Specific Energy Cost Calculator", "cat": "pumps", "art": "pump-life-cycle-cost.html"},
    {"slug": "pump-affinity-laws-calculator", "title": "Pump Affinity Laws Calculator", "cat": "pumps", "art": "vfd-myth-hydraulic-design.html"},
    {"slug": "pump-specific-speed-calculator", "title": "Pump Specific Speed Calculator", "cat": "pumps", "art": "reading-pump-curves.html"},
    {"slug": "hazen-williams-calculator", "title": "Hazen-Williams Friction Loss Calculator", "cat": "hydraulic", "art": "hydraulic-mistakes.html"},
    {"slug": "reynolds-number-calculator", "title": "Flow Velocity and Reynolds Number Calculator", "cat": "hydraulic", "art": "steady-state-analysis.html"},
    {"slug": "minor-losses-k-factor-calculator", "title": "Minor Losses Calculator (K-Method)", "cat": "hydraulic", "art": "hydraulic-mistakes.html"},
    {"slug": "pressure-head-converter", "title": "Pressure and Head Converter", "cat": "hydraulic", "art": "steady-state-analysis.html"},
    {"slug": "darcy-weisbach-calculator", "title": "Darcy-Weisbach Friction Loss Calculator", "cat": "hydraulic", "art": "hydraulic-mistakes.html"},
    {"slug": "thrust-block-calculator", "title": "Thrust Block Sizing Calculator", "cat": "hydraulic", "art": "above-ground-pipeline-design.html"},
    {"slug": "colebrook-white-friction-factor-calculator", "title": "Colebrook-White Friction Factor Calculator", "cat": "hydraulic", "art": "hydraulic-mistakes.html"},
    {"slug": "barlow-formula-pipe-pressure-calculator", "title": "Barlow's Formula Pipe Pressure Calculator", "cat": "pipeline", "art": "carbon-steel-pipeline-cml.html"},
    {"slug": "pipe-deflection-iowa-calculator", "title": "Flexible Pipe Deflection Calculator (Modified Iowa)", "cat": "pipeline", "art": "carbon-steel-pipeline-cml.html"},
    {"slug": "pipe-flotation-buoyancy-calculator", "title": "Pipe Flotation and Buoyancy Calculator", "cat": "pipeline", "art": "above-ground-pipeline-design.html"},
    {"slug": "pipe-thermal-expansion-calculator", "title": "Pipeline Thermal Expansion Calculator", "cat": "pipeline", "art": "building-movement-mep-tall-buildings.html"},
    {"slug": "water-hammer-joukowsky-calculator", "title": "Water Hammer Calculator (Joukowsky)", "cat": "surge", "art": "water-hammer-control-valve.html"},
    {"slug": "wave-speed-calculator", "title": "Pressure Wave Speed Calculator", "cat": "surge", "art": "surge-analysis-risk.html"},
    {"slug": "surge-vessel-sizing-calculator", "title": "Surge Vessel Sizing Calculator", "cat": "surge", "art": "surge-vessel.html"},
    {"slug": "pipeline-critical-time-calculator", "title": "Pipeline Period and Critical Time Calculator", "cat": "surge", "art": "water-hammer-control-valve.html"},
    {"slug": "michaud-slow-closure-surge-calculator", "title": "Slow Valve Closure Surge Calculator (Michaud)", "cat": "surge", "art": "water-hammer-control-valve.html"},
    {"slug": "air-valve-sizing-calculator", "title": "Air Valve Sizing Calculator", "cat": "surge", "art": "combination-air-valves.html"},
    {"slug": "pipe-pressure-class-check-calculator", "title": "Pipe Pressure Class (PN) Check Calculator", "cat": "surge", "art": "mechanical-floors-tall-buildings.html"},
    {"slug": "manning-gravity-pipe-calculator", "title": "Manning's Equation Gravity Pipe Calculator", "cat": "hydraulic", "art": "drainage-stormwater-tall-buildings.html"},
    {"slug": "manning-open-channel-calculator", "title": "Manning's Equation Open Channel Calculator", "cat": "hydraulic", "art": "drainage-stormwater-tall-buildings.html"},
    {"slug": "critical-depth-froude-number-calculator", "title": "Critical Depth and Froude Number Calculator", "cat": "hydraulic", "art": "drainage-stormwater-tall-buildings.html"},
    {"slug": "water-demand-peak-factor-calculator", "title": "Water Demand and Peak Factor Calculator", "cat": "desalination", "art": "domestic-water-tall-buildings.html"},
    {"slug": "storage-reservoir-volume-calculator", "title": "Balancing Storage Volume Calculator", "cat": "desalination", "art": "strategic-water-storage-sizing.html"},
    {"slug": "tank-sizing-calculator", "title": "Reservoir and Tank Sizing Calculator", "cat": "desalination", "art": "strategic-water-storage-sizing.html"},
    {"slug": "chlorine-dose-ct-calculator", "title": "Chlorine Dose and CT Calculator", "cat": "desalination", "art": "chlorine-swro-disinfection.html"},
    {"slug": "hydraulic-retention-time-calculator", "title": "Hydraulic Retention Time Calculator", "cat": "desalination", "art": "greywater-reuse-tall-buildings.html"},
    {"slug": "clarifier-surface-overflow-rate-calculator", "title": "Clarifier Surface Overflow Rate and Weir Loading Calculator", "cat": "desalination", "art": "daf-swro-pretreatment.html"},
    {"slug": "coagulant-chemical-dose-calculator", "title": "Coagulant and Chemical Dose Calculator", "cat": "desalination", "art": "daf-swro-pretreatment.html"},
    {"slug": "weir-flume-flow-calculator", "title": "Weir and Flume Flow Calculator", "cat": "desalination", "art": "nrw-monitoring-netbase-wms.html"},
    {"slug": "economic-pipe-diameter-calculator", "title": "Economic Pipe Diameter Calculator", "cat": "pipeline", "art": "pump-life-cycle-cost.html"},
    {"slug": "chilled-water-flow-calculator", "title": "Chilled Water Flow Calculator", "cat": "hvac", "art": "chilled-water-pumps-tall-buildings.html"},
    {"slug": "cooling-load-calculator", "title": "Cooling Load Calculator (Rule of Thumb)", "cat": "hvac", "art": "cooling-load-modelling-tall-buildings.html"},
    {"slug": "fan-power-calculator", "title": "Fan Power Calculator", "cat": "hvac", "art": "outdoor-air-ventilation-tall-buildings.html"},
    {"slug": "duct-size-calculator", "title": "Duct Size Calculator (Velocity Method)", "cat": "hvac", "art": "mechanical-floors-tall-buildings.html"},
    {"slug": "cable-voltage-drop-calculator", "title": "Cable Voltage Drop Calculator", "cat": "tallmep", "art": "bms-controls-architecture-tall-buildings.html"},
    {"slug": "motor-full-load-current-calculator", "title": "Motor Full-Load Current Calculator", "cat": "tallmep", "art": "vertical-transportation-mep-tall-buildings.html"},
    {"slug": "generator-transformer-sizing-calculator", "title": "Generator and Transformer Sizing Calculator", "cat": "tallmep", "art": "fuel-oil-systems-tall-buildings.html"},
    {"slug": "sprinkler-demand-calculator", "title": "Sprinkler Demand Calculator", "cat": "fire", "art": "firefighting-tall-buildings.html"},
    {"slug": "fire-pump-storage-calculator", "title": "Fire Pump and Water Storage Calculator", "cat": "fire", "art": "firefighting-tall-buildings.html"},
    {"slug": "hunter-fixture-unit-calculator", "title": "Hunter Fixture Unit Demand Calculator", "cat": "plumbing", "art": "domestic-water-tall-buildings.html"},
    {"slug": "hot-water-storage-calculator", "title": "Hot Water Storage Calculator", "cat": "plumbing", "art": "domestic-hot-water-legionella-tall-buildings.html"},
    {"slug": "lift-traffic-calculator", "title": "Lift Traffic Calculator (Handling Capacity and Interval)", "cat": "tallmep", "art": "vertical-transportation-mep-tall-buildings.html"},
    {"slug": "fire-alarm-battery-calculator", "title": "Fire Alarm Battery Calculator", "cat": "tallmep", "art": "bms-controls-architecture-tall-buildings.html"}];
  /* CALC_PAGES:END */

  function pageName() { return window.location.pathname.split('/').pop() || ''; }
  function currentArticle() {
    var p = document.documentElement.getAttribute('data-translation-of') || pageName();
    for (var i = 0; i < ARTICLES.length; i++) if (ARTICLES[i].url === p) return ARTICLES[i];
    return null;
  }
  function isAr() { return (document.documentElement.getAttribute('lang') || '').indexOf('ar') === 0; }
  /* Arabic counts 3 to 10 take the plural */
  function arMin(n) { return (n >= 3 && n <= 10) ? ' دقائق قراءة' : ' دقيقة قراءة'; }
  /* on an Arabic page, point an article at its Arabic translation when there is one */
  function localised(a) {
    if (!isAr() || typeof AR_PAGES === 'undefined') return a;
    var t = AR_PAGES[a.url];
    if (t) return { url: t.url, title: t.title, tag: t.tag, cat: a.cat, thumb: a.thumb, mins: a.mins };
    /* not translated yet: Arabic title, English page, marked as such */
    var at = AR_TITLES[a.url];
    return { url: a.url, title: at || a.title, tag: a.tag, cat: a.cat, thumb: a.thumb, mins: a.mins, en: true };
  }
  function refsAnchor(body) { return body.querySelector('.poe-strip') || body.querySelector('#refs') || body.querySelector('h2[id*="ref"]'); }

  function injectCalcLinks() {
    var body = document.querySelector('.article-body');
    var cur = currentArticle();
    if (!body || !cur || !CALC_PAGES.length || document.querySelector('.calc-strip')) return;
    var direct = CALC_PAGES.filter(function (c) { return c.art === cur.url; });
    var same = CALC_PAGES.filter(function (c) { return c.art !== cur.url && c.cat === cur.cat; });
    var picks = direct.concat(same).slice(0, 4);
    if (!picks.length) return;
    var ar = isAr();
    var el = document.createElement('aside');
    el.className = 'calc-strip';
    el.setAttribute('data-track-src', 'article_calc_strip');
    el.innerHTML = '<p class="calc-strip-t">' + (ar ? 'حاسبات لهذه المقالة' : 'Calculators for this article') + '</p><ul>' +
      picks.map(function (c) { return '<li><a href="' + c.slug + '.html">' + c.title + '</a></li>'; }).join('') +
      '</ul><a class="calc-strip-all" href="calculators.html">' + (ar ? 'كل الحاسبات &larr;' : 'All engineering calculators &rarr;') + '</a>';
    var anchor = refsAnchor(body);
    if (anchor) anchor.parentNode.insertBefore(el, anchor); else body.appendChild(el);
  }

  function injectNextInTopic() {
    var body = document.querySelector('.article-body');
    var cur = currentArticle();
    if (!body || !cur || document.querySelector('.next-topic')) return;
    var same = ARTICLES.filter(function (a) { return a.cat === cur.cat; });
    if (same.length < 2) return;
    var i = same.indexOf(cur), nxt = localised(same[(i + 1) % same.length]);
    var ar = isAr();
    var el = document.createElement('a');
    el.className = 'next-topic';
    el.href = nxt.url;
    el.innerHTML = '<span>' + (ar ? 'التالي في هذا الموضوع' : 'Next in this topic') + '</span><b>' + nxt.title + '</b><i>' + nxt.mins + (ar ? arMin(nxt.mins) + (nxt.en ? ' · بالإنجليزية' : '') : ' min read') + (ar ? ' &larr;' : ' &rarr;') + '</i>';
    var anchor = refsAnchor(body);
    if (anchor) anchor.parentNode.insertBefore(el, anchor); else body.appendChild(el);
  }

  function injectInlineSignup() {
    var body = document.querySelector('.article-body');
    if (!body || document.querySelector('.inline-signup')) return;
    var hs = Array.prototype.filter.call(body.querySelectorAll('h2'), function (h) { return !/ref/i.test(h.id || ''); });
    if (hs.length < 5) return;
    var target = hs[Math.floor(hs.length * 0.6)];
    if (!document.querySelector('iframe[name="mc_hidden"]')) {
      var fr = document.createElement('iframe');
      fr.name = 'mc_hidden'; fr.setAttribute('aria-hidden', 'true'); fr.style.display = 'none';
      document.body.appendChild(fr);
    }
    var ar = isAr();
    var box = document.createElement('div');
    box.className = 'inline-signup';
    box.innerHTML =
      '<p class="is-t">' + (ar ? 'هل تفيدك هذه المقالة؟' : 'Finding this useful?') + '</p>' +
      '<p class="is-d">' + (ar ? 'تصلك المقالات الجديدة عن المياه والبنية التحتية والأنظمة الكهروميكانيكية عبر البريد، مرة أو مرتين في الشهر.'
                               : 'Get new articles on water, infrastructure and MEP engineering by email, once or twice a month.') + '</p>' +
      '<form class="is-f" data-track-src="inline_article" action="https://abokhatwa.us20.list-manage.com/subscribe/post?u=645cde9278168c77168879d6b&amp;id=1891a44d03&amp;f_id=003dc2e1f0" method="post" target="mc_hidden" novalidate>' +
        '<input type="email" name="EMAIL" required aria-label="' + (ar ? 'البريد الإلكتروني' : 'Email address') + '" placeholder="' + (ar ? 'بريدك الإلكتروني' : 'Your email address') + '">' +
        '<div aria-hidden="true" style="position:absolute;left:-5000px;width:0;height:0;overflow:hidden;"><input type="text" name="b_645cde9278168c77168879d6b_1891a44d03" tabindex="-1" value=""></div>' +
        '<button type="submit" class="btn btn-primary">' + (ar ? 'اشترك' : 'Subscribe') + '</button>' +
      '</form><p class="is-m">' + (ar ? 'بلا رسائل مزعجة، ويمكنك إلغاء الاشتراك في أي وقت.' : 'No spam. Unsubscribe anytime.') + '</p>';
    target.parentNode.insertBefore(box, target);
    var form = box.querySelector('form'), msg = box.querySelector('.is-m'), inp = form.querySelector('input[type=email]');
    form.addEventListener('submit', function (e) {
      if (!/^[^@\s]{2,}@[^@\s.]{2,}\.[^@\s]{2,}$/.test(inp.value.trim())) {
        e.preventDefault();
        msg.textContent = ar ? 'أدخل بريدًا إلكترونيًا صحيحًا.' : 'Please enter a valid email address.';
        msg.classList.add('is-err');
        return;
      }
      msg.classList.remove('is-err');
      setTimeout(function () {
        form.style.display = 'none';
        msg.textContent = ar ? 'شكرًا لك. تحقّق من بريدك لتأكيد الاشتراك.' : 'Thank you. Please check your email to confirm your subscription.';
      }, 600);
    });
  }

  function init() {
    injectCSS();
    initProgressBar();
    updateReadingTime();
    injectArticleActions();
    buildTOC();
    injectInlineCTA();
    initCopyButtons();
    renderRelated();
    initBackToTop();
    initSectionRail();
    initTables();
    initSurgeSpaceBoxes();
    injectAppStrip();
    injectCalcLinks();
    injectNextInTopic();
    injectInlineSignup();
    injectCiteBox();
  }


  /* Cite-this-article box with the licence, built from the citation_* tags that scripts/scholar_tags.py writes. */
  function injectCiteBox() {
    var body = document.querySelector('.article-body'), mt = function (n) { var m = document.querySelector('meta[name="' + n + '"]'); return m ? m.content : ''; };
    var title = mt('citation_title'), date = mt('citation_publication_date'), url = mt('citation_fulltext_html_url'), doi = mt('citation_doi');
    if (!body || !title || !date || document.getElementById('citeBox')) return;
    var ar = document.documentElement.lang === 'ar', p = date.split('/'), months = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    if (ar) return;
    var ref = 'Abokhatwa, M. (' + p[0] + ', ' + months[+p[1] - 1] + ' ' + (+p[2]) + '). ' + title + '. abokhatwa.com. ' + (doi ? 'https://doi.org/' + doi : url);
    var box = document.createElement('aside'); box.id = 'citeBox'; box.className = 'cite-box'; box.setAttribute('aria-label', 'Cite this article');
    box.innerHTML = '<div class="cite-head"><b>Cite this article</b><button type="button" class="cite-copy">Copy</button></div><p class="cite-ref"></p>' +
      '<p class="cite-lic">Free to use in teaching, study and other non-commercial work, with credit: <a rel="license" href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a>. For commercial use, <a href="about.html">get in touch</a>.</p>';
    box.querySelector('.cite-ref').textContent = ref;
    box.querySelector('.cite-copy').onclick = function () { var b = this; (navigator.clipboard ? navigator.clipboard.writeText(ref) : Promise.reject()).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1500); }, function () {}); };
    if (!document.getElementById('citeBoxCss')) { var st = document.createElement('style'); st.id = 'citeBoxCss';
      st.textContent = '.cite-box{margin:3rem 0 1rem;padding:16px 20px;border:1px solid var(--border);border-radius:3px;background:var(--bg-2,transparent);}' +
        '.cite-box .cite-head{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px;font-size:14px;color:var(--text-primary);}' +
        '.cite-box .cite-copy{font:inherit;font-size:12px;padding:4px 12px;border:1px solid var(--border);border-radius:3px;background:transparent;color:var(--text-secondary);cursor:pointer;}' +
        '.cite-box .cite-copy:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}' +
        '.article-body .cite-box p{font-size:14px;line-height:1.6;margin:0 0 6px;}.article-body .cite-box .cite-ref{color:var(--text-primary);overflow-wrap:anywhere;}.article-body .cite-box .cite-lic{color:var(--text-tertiary);margin:0;}';
      document.head.appendChild(st); }
    body.appendChild(box);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

})();
