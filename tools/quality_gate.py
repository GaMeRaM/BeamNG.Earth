#!/usr/bin/env python3
"""Bounded foundation regression gate. Uses synthetic data, not a gameplay benchmark.

Run after installing server/requirements.txt, lupa and scipy and building tools/build_native.py.
The existing full server suite remains available through tools/run_tests.py.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULES = (
    "test_protocol", "test_protocol_agreement", "test_geodesy", "test_cache",
    "test_budget", "test_class_grid", "test_install", "test_updates", "test_selfupdate", "test_bmplaunch",
    "test_launcher_linux", "test_launcher_lifecycle", "test_process_lifecycle", "test_srvrestart",
    "test_connection_cleanup", "test_initial_loading", "test_tile_ownership", "test_matslots", "test_stream_reconnect",
    "test_netfetch", "test_mapdata", "test_rangeread", "test_grading", "test_deck_ground", "test_roadz", "test_roadz_inputs",
    "test_road_seams", "test_drivability", "test_determinism", "test_npyguard", "test_roadgeo", "test_fast", "test_snowpack", "test_restart",
    "test_revisit", "test_revisit_side", "test_revisitpack", "test_plancache", "test_bake_formats", "test_chunkcache", "test_pools",
    "test_plan_neutral", "test_seamprobe", "test_ground_rules", "test_cip_pin",
    "test_prefetch_chain", "test_demand", "test_roadwidth", "test_roadcorners",
    "test_sketchfab_assets", "test_subsea_tunnels", "test_tunnels",
    "test_host_package", "test_carriageway_solver",
    "test_portugal_imagery",
    "test_rail_crossing_assets",
    "test_native_stress",
    "test_bridge_level_spans",
    "test_container",
    "test_designs", "test_de_signs", "test_germany", "test_lane_rules", "test_regionaldata", "test_bdtopo",
    'test_test_runner', 'test_threedmr', 'test_deckspans', 'test_detail', 'test_farglobal',
    'test_lidarz', 'test_rail_yield', 'test_veg_geo_jobs', 'test_veg_cell_singleflight', 'test_serverlist_pages',
    'test_terrainprefill', 'test_tls_context', 'test_osmfuel_tiles', 'test_areas', 'test_countrybounds',
    'test_credits', 'test_graphics', 'test_imagery', 'test_lanesections', 'test_navgraph',
    'test_railprofile', 'test_railtags', 'test_retex', 'test_server', 'test_bldhz',
    'test_geocode_categories', 'test_osm_building_colours', 'test_osm_building_years', 'test_road_underpass_signs', 'test_watchdog_cpu',
    'test_shared_gate', 'test_building_parts_rules', 'test_nycshards', 'test_rail_underpass_metadata', 'test_bridge_auto',
    'test_beach_prefix', 'test_carriageway_components', 'test_beaches', 'test_ru_infrastructure', 'test_furniture',
    'test_buildings', 'test_roads', 'test_blockworker', 'test_roadsigns', 'test_townentry',
    'test_markings', 'test_sign_packaging', 'test_walk_clearance', 'test_sidewalk_collision', 'test_islands',
    'test_carriageway_cell_seams', 'test_junction_landing', 'test_junction_corridor', 'test_junction_pads', 'test_approaches',
    'test_bridge_junction_surface', 'test_building_passages', 'test_bridge_chain_clearance', 'test_bridge_copy_identity', 'test_under_deck',
    'test_underpass_profiles', 'test_bridge_clearance', 'test_crossings', 'test_carriageways', 'test_package_stamps',
    'test_gradesep', 'test_bridgeattachments', 'test_railways', 'test_footbridges', 'test_guardrails',
    'test_powerlines', 'test_power_clearance', 'test_vegetation', 'test_building_overrides', 'test_lamp_collision',
    'test_seacarve', 'test_tilepublish', 'test_colormatch', 'test_cpupin', 'test_asyncsubmit',
    'test_logqueue', 'test_staging', 'test_abutment_pad', 'test_workcancel', 'test_reach',
    'test_abandon', 'test_grade_binned', 'test_farpvs', 'test_ground_standin', 'test_ground_square',
    'test_far_first', 'test_halo_reads', 'test_enginepatch', 'test_prov_refresh', 'test_memwatch',
    'test_portals', 'test_road_clearance', 'test_roadlayercache', 'test_speed242', 'test_tilecuts',
    'test_deckjoins', 'test_deckpad_levels', 'test_warm_queue', 'test_native_threads', 'test_paintlist',
    'test_chain_short', 'test_chainview_prefer', 'test_subsea_final', 'test_stale_revisit', 'test_build_decisions',
    'test_server_list', 'test_preload_place', 'test_enu_ahead', 'test_regional_geotiles', 'test_decisions',
    'test_latework', 'test_enginepatch_terfast', 'test_aerialpacks', 'test_base_photo_revisit', 'test_blockcache',
    'test_bnwt', 'test_farrestore', 'test_photo_lawns_in_use', 'test_revisit_scopes', 'test_world_reset',
    'test_build_mt_bindings', 'test_experimental', 'test_gameinstall', 'test_ground_lines_near', 'test_launcher_packaging',
    'test_mtarchive', 'test_ramp_envelope', 'test_telemetry',
    "test_check_locales_tool", "test_i18n_readable",
)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--par", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=600, help="seconds per Python test module")
    args = ap.parse_args()
    if args.par < 1 or args.timeout < 1:
        ap.error("--par and --timeout must be positive")
    # Optional cached-world tests must not silently change the CI workload on a developer's machine.
    os.environ.pop("BNGE_UPDATE_GOLDEN", None)
    os.environ["BNGE_QUALITY_GATE"] = "1"
    os.environ["BNGE_ROADGEO_REAL"] = "0"
    # Fail before tests instead of accepting skipped native/data-provider coverage.
    sys.path.insert(0, str(ROOT / "server"))
    import fast
    import duckdb
    import fsspec
    import lupa.luajit21
    import lupa.lua53
    import scipy.optimize       # test-only independent reference for the native carriageway QP
    fast.require(fast.MIN_VERSION, "quality gate")
    print(f"Python {sys.version.split()[0]}, earthfast {fast._ef.VERSION}, "
          f"DuckDB {duckdb.__version__}, fsspec {fsspec.__version__}", flush=True)
    commands = [
        [sys.executable, "tools/check_locales.py", "--require-all"],
        [sys.executable, "tools/run_tests.py", *(n for n in MODULES if n != "test_credits"), "--par", str(args.par),
         "--timeout", str(args.timeout), "--logs", "build/quality-tests"],
        # The moving far-field credits session has a fixed deadline; isolate it from other test servers.
        [sys.executable, "tools/run_tests.py", "test_credits", "--par", "1",
         "--timeout", str(args.timeout), "--logs", "build/quality-credits-tests"],
        [sys.executable, "tools/run_lua_tests.py"],
        ["node", "--test", "mod/tests/test_mapmath.mjs", "mod/tests/test_mapsearch.mjs", "mod/tests/test_paste.mjs", "server/tests/test_mapmath.mjs", "mod/tests/test_ui_lifecycle.mjs", "mod/tests/test_restart_box.mjs", "mod/tests/test_mainmenu_tile.mjs", "mod/tests/test_mapstops.mjs", "mod/tests/test_airconsent.mjs", "mod/tests/test_i18n.mjs"],
        ["cargo", "test", "--locked", "--manifest-path", "native/serverlist/Cargo.toml"],
        [sys.executable, "tools/package.py", "--beammp", "--out", "build/quality-packages"],
    ]
    for command in commands:
        print("+ " + " ".join(command), flush=True)
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
