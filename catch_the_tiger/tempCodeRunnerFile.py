# catch_the_tiger/main.py
from __future__ import annotations
import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import sys as _sys, pygame, time
from dataclasses import dataclass

from catch_the_tiger.core.env import create_env, ENV_DEFAULTS
from catch_the_tiger.core.signal import compute_signals 
from catch_the_tiger.core.metrics import RunMetrics, Timer
from catch_the_tiger.core.replay import ReplayLog
from catch_the_tiger.core.utils import neighbors4
from catch_the_tiger.core.pathfinding import astar

from catch_the_tiger.ui.renderer import Renderer, COLORS
from catch_the_tiger.ui.buttons import Button

from catch_the_tiger.algorithms.base import AlgoAPI, AlgoContext
from catch_the_tiger.algorithms.brute_force import BruteForce
from catch_the_tiger.algorithms.greedy import Greedy
from catch_the_tiger.algorithms.bfs import BFSExplore
from catch_the_tiger.algorithms.dfs import DFSExplore
from catch_the_tiger.algorithms.genetic import GeneticSearch

ALGO_CLASSES = [
    BruteForce, Greedy, BFSExplore, DFSExplore, GeneticSearch
]

DEFAULT_ROWS = 25
DEFAULT_COLS = 41 

@dataclass
class Config:
    rows: int = DEFAULT_ROWS
    cols: int = DEFAULT_COLS
    seed: int | None = None
    delay_ms: int = 0 
    show_tiger_on_finish: bool = True

def _algo_name(cls): return cls.name

def run():
    pygame.init()
    
    peak_elements = 0
    current_elements = 0
    
    try:
        base_path = os.path.dirname(os.path.abspath(__file__))
    except NameError: 
        base_path = os.getcwd() 

    assets_path = os.path.join(base_path, "assets", "sounds")
    
    pygame.mixer.init()
    try:
        music_wait_path = os.path.join(assets_path, "gem.ogg")
        music_run_path = os.path.join(assets_path, "tick.ogg") 
        win_sound_path = os.path.join(assets_path, "ahh.wav")
        
        win_sound = pygame.mixer.Sound(win_sound_path)
        current_music_state = None
        
        if not os.path.exists(win_sound_path):
            pass
    except Exception as e:
        music_wait_path, music_run_path = None, None
        win_sound = None
        current_music_state = 'error'
    
    cfg = Config()
    
    params = ENV_DEFAULTS.copy()
    params["useMaze"] = True
    params["moveAgent"] = True
    
    try:
        info = pygame.display.Info()
        W, H = info.current_w, info.current_h
    except pygame.error:
        W, H = 1280, 720
        
    screen = pygame.display.set_mode((W, H), pygame.NOFRAME)
    pygame.display.set_caption("Catch The Tiger – Algorithm Battle")

    gs = create_env(cfg.rows, cfg.cols, cfg.seed, params)
    
    _initial_agent_idx = gs.agent_idx
    _initial_walls = set(gs.walls) if getattr(gs, "walls", None) is not None else set()

    renderer: Renderer | None = None
    buttons: list[Button] = []
    panel_x, panel_y, y_button_next = 0, 0, 0
    ui_font: pygame.font.Font | None = None
    
    algo: AlgoAPI | None = None
    ctx: AlgoContext | None = None
    current_path: list[int] = []
    target_pending: int | None = None
    algo_idx = 0
    
    metrics = RunMetrics()
    replay = ReplayLog()
    
    paused = True 
    finished = False
    reveal = False 
    placing_tiger = False
    
    full_movement_path: list[int] = [] 
    
    running_time_ms = 0.0
    last_frame_time = time.perf_counter()

    def _on_toggle_pause():
        nonlocal paused
        paused = not paused

    def _on_reset(): reset(keep_maze=True)
    def _on_newmaze(): reset(keep_maze=False)
    def _on_faster(): cfg.delay_ms = max(0, cfg.delay_ms - 5)
    def _on_slower(): cfg.delay_ms = min(500, cfg.delay_ms + 5)
    
    def _on_place_tiger():
        nonlocal placing_tiger, reveal
        reset(keep_maze=True)
        placing_tiger = True
        reveal = True 

    def rebuild_algo():
        nonlocal algo, ctx, current_path, target_pending, algo_idx
        
        ctx = AlgoContext(
            readSignal=lambda idx: gs.grid.cells[idx].signal,
            isScanned=lambda idx: idx in gs.scanned, 
            rows=gs.rows,
            cols=gs.cols,
            neighbors4=lambda idx: [
                n for n in neighbors4(idx, gs.rows, gs.cols) 
                if n not in gs.walls
            ],
            stepLimit=gs.max_steps
        )
        
        algo = ALGO_CLASSES[algo_idx]()
        algo.init(ctx, agent_start_idx=gs.agent_idx, seed=gs.rng.randint(1, 10_000))
        current_path = []
        target_pending = None

    def rebuild_ui():
        nonlocal renderer, buttons, panel_x, panel_y, y_button_next, ui_font, algo_idx
        
        pad = 16
        btn_w, btn_h = 230, 40
        panel_width_fixed = btn_w + pad + 24
        available_width = W - panel_width_fixed - pad
        available_height = H - (pad * 2)
        cell_size_w = (available_width - (gs.cols * 2)) // gs.cols
        cell_size_h = (available_height - (gs.rows * 2)) // gs.rows
        
        cell_size = max(4, min(cell_size_w, cell_size_h)) 
        
        renderer = Renderer(screen, cell_size=cell_size, pad=pad) 
        
        ui_font = pygame.font.SysFont('consolas', 18)
        buttons.clear()
        panel_x = W - panel_width_fixed + pad 
        panel_y = 24
        y_button_next = panel_y

        def make_algo_button(i, y_pos):
            def _on():
                nonlocal algo_idx
                algo_idx = i
                reset(keep_maze=True) 
            return Button((panel_x, y_pos, btn_w, btn_h), _algo_name(ALGO_CLASSES[i]), ui_font, (0,100,0), (0,150,0), _on)

        for i in range(len(ALGO_CLASSES)):
            buttons.append(make_algo_button(i, y_button_next))
            y_button_next += btn_h + 12
        
        y_button_next += 12
        buttons.append(Button((panel_x, y_button_next, btn_w, btn_h), "Run / Pause (SPACE)", ui_font, (60, 120, 60),(80, 160, 80), _on_toggle_pause)); y_button_next += btn_h + 12
        buttons.append(Button((panel_x, y_button_next, btn_w, btn_h), "Reset (keep maze)", ui_font, (60,60,120),(80,80,160), _on_reset)); y_button_next += btn_h + 12
        buttons.append(Button((panel_x, y_button_next, btn_w, btn_h), "New Maze (fresh)", ui_font, (100,60,120),(140,80,160), _on_newmaze)); y_button_next += btn_h + 12
        
        buttons.append(Button((panel_x, y_button_next, btn_w, btn_h), "Place Tiger (P)", ui_font, (120, 100, 60),(160, 130, 80), _on_place_tiger)); y_button_next += btn_h + 12
        
        buttons.append(Button((panel_x, y_button_next, btn_w, btn_h), "Faster (→)", ui_font, (60,120,120),(80,160,160), _on_faster)); y_button_next += btn_h + 12
        buttons.append(Button((panel_x, y_button_next, btn_w, btn_h), "Slower (←)", ui_font, (60,120,120),(80,160,160), _on_slower)); y_button_next += btn_h + 12
    
    def reset(newRows=None, newCols=None, keep_maze=True):
        nonlocal gs, metrics, replay, finished, reveal, current_path, target_pending, _initial_agent_idx, _initial_walls
        nonlocal params, full_movement_path, cfg
        nonlocal running_time_ms, last_frame_time, paused
        nonlocal placing_tiger
        nonlocal current_music_state 
        nonlocal peak_elements, current_elements
        
        grid_size_changed = False
        if newRows is None: newRows = cfg.rows
        if newCols is None: newCols = cfg.cols
        if params.get("useMaze", True):
            if newRows % 2 == 0: newRows -= 1
            if newCols % 2 == 0: newCols -= 1
        
        newRows = max(15, min(301, newRows)) 
        newCols = max(15, min(301, newCols))

        if cfg.rows != newRows or cfg.cols != newCols:
            cfg.rows = newRows
            cfg.cols = newCols
            grid_size_changed = True
        
        _was_placing = placing_tiger
        placing_tiger = False
        
        if grid_size_changed:
            gs = create_env(cfg.rows, cfg.cols, None, params)
            _initial_agent_idx = gs.agent_idx
            _initial_walls = set(gs.walls) if getattr(gs, "walls", None) is not None else set()
            rebuild_ui() 
        
        elif not keep_maze:
            gs = create_env(cfg.rows, cfg.cols, None, params)
            _initial_agent_idx = gs.agent_idx
            _initial_walls = set(gs.walls) if getattr(gs, "walls", None) is not None else set()
        
        else:
            gs.agent_idx = _initial_agent_idx
            gs.scanned = set()
            gs.step = 0
            for cell in gs.grid.cells:
                if cell.idx in gs.walls: cell.state = 'trap'
                else: cell.state = 'unknown'
        
        if not _was_placing:
            compute_signals(gs.grid, gs.tiger_idx, params["S0"], params["k"], params["sigma"], gs.rng)
        else:
            gs.tiger_idx = gs.agent_idx
            placing_tiger = True 

        metrics = RunMetrics() 
        replay = ReplayLog() 
        finished = False
        reveal = False 
        current_path = []
        target_pending = None
        full_movement_path = [gs.agent_idx] 
        rebuild_algo()

        start_cell_idx = gs.agent_idx
        if start_cell_idx not in gs.walls:
            gs.scanned.add(start_cell_idx)
            cell = gs.grid.cells[start_cell_idx]
            if cell.state != 'trap':
                cell.state = 'scanned'
            
            hit = (start_cell_idx == gs.tiger_idx)
            replay.add(gs.step, 'scan', start_cell_idx, hit, cell.signal)
            if hit:
                if win_sound:
                    win_sound.play() 
                    current_music_state = 'stop' 
                finished = True

        running_time_ms = 0.0
        metrics.runtime_ms = 0.0
        last_frame_time = time.perf_counter()
        paused = True 
        
        peak_elements = 0
        current_elements = 0
        if algo:
            try:
                current_elements = algo.get_element_count()
                peak_elements = current_elements
            except AttributeError:
                current_elements = 0
                peak_elements = 0

    rebuild_ui()
    rebuild_algo()
    last_frame_time = time.perf_counter() 
    clock = pygame.time.Clock()

    with Timer() as tmr_total: 
        last_step_time = 0
        
        while True:
            # === LOGIC NHẠC ===
            if current_music_state != 'error':
                new_music_state = None
                if finished:
                    new_music_state = 'stop'
                elif paused or placing_tiger:
                    new_music_state = 'wait'
                else: 
                    new_music_state = 'run' 

                if new_music_state != current_music_state:
                    if new_music_state == 'stop':
                        pygame.mixer.music.stop()
                    elif new_music_state == 'wait' and music_wait_path:
                        pygame.mixer.music.load(music_wait_path)
                        pygame.mixer.music.play(-1) 
                    elif new_music_state == 'run' and music_run_path:
                        pygame.mixer.music.load(music_run_path)
                        pygame.mixer.music.play(-1)
                    
                    current_music_state = new_music_state
            # ===================
            
            for e in pygame.event.get():
                if e.type == pygame.QUIT: 
                    pygame.mixer.music.stop() 
                    pygame.quit(); _sys.exit(0)
                
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and placing_tiger:
                    if renderer: 
                        s = renderer.cell_size
                        pad = renderer.pad
                        
                        mx, my = e.pos
                        c = (mx - pad) // (s + 2)
                        r = (my - pad) // (s + 2)
                        
                        if 0 <= r < gs.rows and 0 <= c < gs.cols:
                            new_tiger_idx = r * gs.cols + c
                            if new_tiger_idx not in gs.walls:
                                gs.tiger_idx = new_tiger_idx
                                compute_signals(gs.grid, gs.tiger_idx, params["S0"], params["k"], params["sigma"], gs.rng)
                                placing_tiger = False 
                                reveal = False 
                
                elif e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE: 
                        pygame.mixer.music.stop() 
                        pygame.quit(); _sys.exit(0)
                    elif e.key == pygame.K_SPACE: _on_toggle_pause()
                    elif e.key == pygame.K_r: reset(keep_maze=True)
                    elif e.key == pygame.K_p: _on_place_tiger()
                    elif e.key == pygame.K_RIGHT: _on_faster()
                    elif e.key == pygame.K_LEFT: _on_slower()
                    
                    elif e.key == pygame.K_UP: reset(newRows=cfg.rows + 20, keep_maze=False)
                    elif e.key == pygame.K_DOWN: reset(newRows=cfg.rows - 20, keep_maze=False) 
                    
                for b in buttons: b.handle_event(e)

            now = time.perf_counter()
            delta_time_ms = (now - last_frame_time) * 1000.0
            if not paused and not finished and not placing_tiger:
                running_time_ms += delta_time_ms 
            metrics.runtime_ms = running_time_ms 
            last_frame_time = now

            if not paused and not finished and not placing_tiger and (pygame.time.get_ticks() - last_step_time >= cfg.delay_ms):
                last_step_time = pygame.time.get_ticks()

                if current_path:
                    if current_path and current_path[0] == gs.agent_idx:
                        current_path.pop(0)
                        
                    if current_path:
                        gs.agent_idx = current_path.pop(0) 
                        full_movement_path.append(gs.agent_idx)
                        
                        idx_vua_den = gs.agent_idx 

                        if idx_vua_den not in gs.scanned:
                            cell = gs.grid.cells[idx_vua_den]
                            if cell.state != 'trap': 
                                cell.state = 'scanned'
                            gs.scanned.add(idx_vua_den) 

                            hit = (idx_vua_den == gs.tiger_idx) 
                            gs.step += 1 
                            metrics.steps = gs.step
                            replay.add(gs.step, 'move_scan', idx_vua_den, hit, cell.signal)
                            
                            if hit and win_sound:
                                # Chỉ dừng nhạc nếu KHÔNG phải là chế độ Vét Cạn (Exhaustive)
                                # Hoặc có thể dừng nhạc 'tick' để nghe 'ahh', sau đó lại chạy tiếp
                                pygame.mixer.music.stop()
                                win_sound.play()
                                current_music_state = 'stop' 
                            
                            if hit:
                                # === LOGIC THAY ĐỔI Ở ĐÂY ===
                                # Nếu thuật toán được đánh dấu là 'exhaustive' (vét cạn triệt để), 
                                # KHÔNG dừng game ngay. Để nó chạy tiếp đến khi tự stop.
                                if getattr(algo, 'exhaustive', False):
                                    pass # Vẫn tiếp tục chạy
                                else:
                                    finished = True
                                # ============================
                        
                    else: 
                        if target_pending is not None:
                            target_pending = None
                
                else:
                    if algo and not finished: 
                        action = algo.next() 
                        
                        try:
                            current_elements = algo.get_element_count()
                            if current_elements > peak_elements:
                                peak_elements = current_elements
                        except AttributeError:
                            current_elements = 0 
                        
                        if action['action'] == 'stop':
                            finished = True
                        
                        elif action['action'] == 'scan':
                            target = action['target']
                            
                            if target >= (gs.rows*gs.cols) or target in gs.walls or target < 0: 
                                candidates = [i for i in range(gs.rows*gs.cols) if i not in gs.walls and i not in gs.scanned]
                                if not candidates: 
                                    finished = True 
                                else:
                                    ar, ac = divmod(gs.agent_idx, gs.cols)
                                    target = min(candidates, key=lambda i: abs((i//gs.cols)-ar)+abs((i%gs.cols)-ac))
                            
                            blocked_for_pathfinding = gs.walls.copy()
                            
                            path, astar_peak = astar(gs.agent_idx, target, gs.rows, gs.cols, blocked_for_pathfinding)
                            
                            if astar_peak > peak_elements:
                                peak_elements = astar_peak
                            
                            if path is None: 
                                finished = True 
                            else:
                                current_path = path[:]
                                target_pending = target

            screen.fill(COLORS['bg'])

            if renderer:
                show_tiger_now = (finished and cfg.show_tiger_on_finish) or placing_tiger
                renderer.draw_grid(gs, show_tiger=show_tiger_now, draw_heatmap=True)

            if finished and renderer:
                path_to_draw = []
                tiger_found_pos = None
                
                for event in replay.events:
                    if event['hit']:
                        tiger_found_pos = event['idx']
                        break
                
                if tiger_found_pos is not None:
                    blocked_mask = set()
                    total_cells = gs.rows * gs.cols
                    for i in range(total_cells):
                        if i not in gs.scanned:
                            blocked_mask.add(i)
                    
                    if _initial_agent_idx in blocked_mask: blocked_mask.remove(_initial_agent_idx)
                    if tiger_found_pos in blocked_mask: blocked_mask.remove(tiger_found_pos)
                    blocked_mask.update(gs.walls)

                    optimal_path, _ = astar(_initial_agent_idx, tiger_found_pos, gs.rows, gs.cols, blocked_mask)
                    if optimal_path: 
                        path_to_draw = optimal_path
                else:
                    path_to_draw = full_movement_path
                
                if path_to_draw:
                    renderer.draw_path(path_to_draw, gs.rows, gs.cols, color=COLORS['path'], draw_dots=True, draw_line=True)

            info_x = panel_x
            info_y = y_button_next + 20
            
            if renderer:
                renderer.text(f"Grid: {gs.cols}x{gs.rows}", info_x, info_y); info_y += 22
                renderer.text(f"Algo: {_algo_name(ALGO_CLASSES[algo_idx])}", info_x, info_y); info_y += 22
                
                runtime_sec = metrics.runtime_ms / 1000.0

                # Kiểm tra xem đã tìm thấy hổ chưa (để hiển thị text khi đang vét cạn)
                tiger_found_in_replay = any(e['hit'] for e in replay.events)

                if finished:
                    total_moves_made = len(full_movement_path)
                    
                    optimal_path_len = 0
                    tiger_found_pos = None
                    for event in replay.events:
                        if event['hit']:
                            tiger_found_pos = event['idx']; break
                    
                    if tiger_found_pos is not None:
                        blocked_mask = set()
                        total_cells = gs.rows * gs.cols
                        for i in range(total_cells):
                            if i not in gs.scanned:
                                blocked_mask.add(i)
                        if _initial_agent_idx in blocked_mask: blocked_mask.remove(_initial_agent_idx)
                        if tiger_found_pos in blocked_mask: blocked_mask.remove(tiger_found_pos)
                        blocked_mask.update(gs.walls)
                        
                        optimal_path, _ = astar(_initial_agent_idx, tiger_found_pos, gs.rows, gs.cols, blocked_mask)
                        if optimal_path: 
                            optimal_path_len = len(optimal_path)
                    
                    renderer.text(f"Runtime: {runtime_sec:.2f} s", info_x, info_y); info_y += 22
                    renderer.text(f"Total Moves: {total_moves_made}", info_x, info_y); info_y += 22
                    if optimal_path_len > 0:
                        renderer.text(f"Optimal Path (Explored): {optimal_path_len}", info_x, info_y); info_y += 22
                    else:
                        renderer.text(f"Optimal Path: N/A (Lost)", info_x, info_y); info_y += 22
                    
                    renderer.text(f"Peak Mem (Elements): {peak_elements}", info_x, info_y); info_y += 22

                else:
                    renderer.text(f"Runtime: {runtime_sec:.2f} s", info_x, info_y); info_y += 22 
                    renderer.text(f"Steps (Moves): {gs.step}", info_x, info_y); info_y += 22
                    
                    renderer.text(f"Mem (Elements): {current_elements}", info_x, info_y); info_y += 22
                    
                    delay_text = f"Delay: {cfg.delay_ms} ms"
                    if placing_tiger:
                        delay_text = "CLICK TO PLACE TIGER"
                    elif paused:
                        delay_text += " (PAUSED)"
                    # === THÊM DÒNG THÔNG BÁO TRẠNG THÁI VÉT CẠN ===
                    elif tiger_found_in_replay and getattr(algo, 'exhaustive', False):
                        delay_text = "TARGET FOUND! EXHAUSTIVE SCAN..."
                    # ================================================
                    renderer.text(delay_text, info_x, info_y); info_y += 22

            for b in buttons: b.draw(screen)

            pygame.display.flip()
            clock.tick(60)

    metrics.runtime_ms = running_time_ms
    print("--- Run Summary ---"); print(metrics)
    print(f"Peak Memory (Elements): {peak_elements}") 
    print("--- Replay Log (JSON) ---"); print(replay.to_json())

if __name__ == "__main__":
    run()