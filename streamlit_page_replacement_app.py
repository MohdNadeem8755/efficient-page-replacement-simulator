import streamlit as st
import time
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from collections import deque, defaultdict

# =========================================================
# 1. CYBERPUNK CSS ENGINE (High-Fidelity Graphics)
# =========================================================
def inject_custom_css():
    st.markdown("""
    <style>
        /* IMPORT FONTS */
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Roboto+Mono:wght@400;700&display=swap');
        
        /* GLOBAL THEME */
        .stApp {
            background-color: #050510;
            background-image: 
                linear-gradient(rgba(0, 242, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 242, 255, 0.03) 1px, transparent 1px);
            background-size: 20px 20px;
            color: #e0e0e0;
            font-family: 'Roboto Mono', monospace;
        }
        
        /* HEADER STYLING (Bordered & Colored) */
        h1, h2, h3 {
            font-family: 'Roboto Mono', monospace;
            text-transform: uppercase;
            letter-spacing: 2px;
            color: #fff;
            
            /* Border matching the background color */
            border: 3px solid #050510;
            
            /* Background to make the border visible */
            background-color: rgba(0, 242, 255, 0.1); 
            padding: 8px 15px;
            border-radius: 8px;
            text-shadow: none;
            margin-bottom: 15px;
        }
        
        /* MEMORY BLOCK CONTAINER */
        .mem-grid {
            display: flex;
            gap: 15px;
            padding: 20px;
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(0, 242, 255, 0.2);
            border-radius: 10px;
            justify-content: center;
            flex-wrap: wrap;
            box-shadow: inset 0 0 20px rgba(0,0,0,0.8);
        }

        /* INDIVIDUAL MEMORY FRAMES */
        .mem-frame {
            width: 80px;
            height: 100px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            background: #0a0a15;
            border: 2px solid #333;
            border-radius: 8px;
            font-size: 1.8rem;
            font-weight: 900;
            position: relative;
            transition: all 0.3s ease;
            font-family: 'Orbitron', sans-serif;
        }
        
        .frame-idx {
            font-size: 0.6rem;
            color: #555;
            position: absolute;
            top: 4px;
            left: 6px;
            font-family: 'Roboto Mono', monospace;
        }

        /* ANIMATION STATES */
        .status-hit {
            border-color: #39ff14; /* Neon Green */
            color: #39ff14;
            box-shadow: 0 0 15px #39ff14, inset 0 0 10px #39ff14;
            transform: scale(1.1);
            z-index: 10;
        }
        
        .status-miss-fill {
            border-color: #00f2ff; /* Neon Cyan */
            color: #00f2ff;
            box-shadow: 0 0 15px #00f2ff;
        }

        .status-evicted {
            border-color: #ff00ff; /* Neon Magenta */
            color: #ff00ff;
            animation: glitch 0.4s cubic-bezier(.25,.46,.45,.94) both infinite;
            box-shadow: 0 0 20px #ff00ff;
        }
        
        /* GLITCH ANIMATION */
        @keyframes glitch {
            0% { transform: translate(0) }
            20% { transform: translate(-2px, 2px) }
            40% { transform: translate(-2px, -2px) }
            60% { transform: translate(2px, 2px) }
            80% { transform: translate(2px, -2px) }
            100% { transform: translate(0) }
        }

        /* TERMINAL LOG STYLING */
        .terminal-log {
            font-family: 'Roboto Mono', monospace;
            background: #000;
            border: 1px solid #333;
            color: #0f0;
            padding: 10px;
            height: 150px;
            overflow-y: auto;
            font-size: 0.85rem;
            border-radius: 5px;
        }
        .log-entry-miss { color: #ff00ff; }
        .log-entry-hit { color: #39ff14; }
        
        /* BUTTON STYLING */
        .stButton>button {
            border: 1px solid #00f2ff;
            color: #00f2ff;
            background: transparent;
            font-family: 'Orbitron', sans-serif;
            transition: 0.3s;
        }
        .stButton>button:hover {
            background: #00f2ff;
            color: #000;
            box-shadow: 0 0 20px #00f2ff;
        }
    </style>
    """, unsafe_allow_html=True)

# =========================================================
# 2. ALGORITHMIC CORE (The Logic)
# =========================================================

class SimulationEngine:
    def __init__(self, algo, frames_capacity, ref_string, eal_params):
        self.algo = algo
        self.capacity = frames_capacity
        self.pages = ref_string
        self.eal_params = eal_params
        
        # State Variables
        self.frames = []          
        self.frameset = set()     
        self.faults = 0
        self.hits = 0
        self.step_idx = 0
        self.logs = []
        
        # Algo Specific Data
        self.fifo_queue = deque()
        self.lru_stack = []        
        self.freq = defaultdict(int)
        self.last_use = {}
        self.energy = defaultdict(lambda: 1.0) 
        self.history_matrix = []

    def step(self):
        if self.step_idx >= len(self.pages):
            return None # Simulation Complete

        page = self.pages[self.step_idx]
        current_time = self.step_idx + 1
        
        hit = page in self.frameset
        evicted = None
        status_code = "HIT"
        
        # --- 1. HANDLE HIT ---
        if hit:
            self.hits += 1
            status_code = "HIT"
            
            if self.algo == "LRU":
                self.lru_stack.remove(page)
                self.lru_stack.append(page)
            elif self.algo == "Hybrid (EAL)":
                self.freq[page] += 1
                self.last_use[page] = current_time
                
        # --- 2. HANDLE MISS ---
        else:
            self.faults += 1
            
            # Case A: Memory has space
            if len(self.frames) < self.capacity:
                status_code = "MISS (FILL)"
                self.frames.append(page)
                self.frameset.add(page)
                
                if self.algo == "FIFO": self.fifo_queue.append(page)
                elif self.algo == "LRU": self.lru_stack.append(page)
                elif self.algo == "Hybrid (EAL)":
                    self.freq[page] += 1
                    self.last_use[page] = current_time
                    
            # Case B: Memory Full (EVICTION REQUIRED)
            else:
                status_code = "MISS (EVICT)"
                
                if self.algo == "FIFO":
                    evicted = self.fifo_queue.popleft()
                elif self.algo == "LRU":
                    evicted = self.lru_stack.pop(0) 
                    self.lru_stack.append(page)      
                elif self.algo == "Hybrid (EAL)":
                    scores = {}
                    total_freq = max(1, sum(self.freq.values()))
                    for p in self.frames:
                        Pf = self.freq[p] / total_freq
                        L = current_time - self.last_use[p]
                        R = L  
                        F = self.freq[p]
                        score = (
                            self.eal_params['alpha'] * (1 - Pf) +
                            self.eal_params['beta'] * self.energy[p] +
                            self.eal_params['gamma'] * L +
                            self.eal_params['delta'] * R -
                            self.eal_params['epsilon'] * F
                        )
                        scores[p] = score
                    evicted = max(scores, key=scores.get)
                    self.freq[page] += 1
                    self.last_use[page] = current_time

                # Swap
                idx = self.frames.index(evicted)
                self.frames[idx] = page
                self.frameset.remove(evicted)
                self.frameset.add(page)
                
                if self.algo == "FIFO": self.fifo_queue.append(page)

        # Snapshot
        snap = list(self.frames)
        while len(snap) < self.capacity: snap.append(None)
        self.history_matrix.append(snap)
        
        result = {
            "time": current_time,
            "page": page,
            "status": status_code,
            "frames": list(self.frames),
            "evicted": evicted,
            "hit": hit
        }
        self.logs.append(result)
        self.step_idx += 1
        return result

# =========================================================
# 3. UI RENDERING LOGIC
# =========================================================

def render_memory_grid(frames, capacity, target_page, evicted_page, status):
    html = '<div class="mem-grid">'
    for i in range(capacity):
        content = "&nbsp;"
        css_class = "mem-frame"
        if i < len(frames):
            val = frames[i]
            content = str(val)
            if val == target_page and status == "HIT":
                css_class += " status-hit"
            elif val == target_page and "MISS" in status:
                css_class += " status-miss-fill"
            
        html += f"""<div class="{css_class}"><div class="frame-idx">FRM_{i}</div>{content}</div>"""
    
    html += "</div>"
    if evicted_page is not None:
        html += f"""<div style="text-align:center; margin-top:10px; color:#ff00ff; font-weight:bold; animation: glitch 0.5s infinite;">
            ⚠️ FRAME EVICTION DETECTED: PAGE {evicted_page} REMOVED</div>"""
    return html

def render_heatmap(history, capacity):
    """Creates the Execution Trace Heatmap"""
    if not history: return go.Figure()
    z_data, text_data = [], []
    for frame_idx in range(capacity):
        row, txt_row = [], []
        for time_step in history:
            val = time_step[frame_idx] if frame_idx < len(time_step) else None
            if val is not None:
                row.append(val)
                txt_row.append(str(val))
            else:
                row.append(None)
                txt_row.append("")
        z_data.append(row)
        text_data.append(txt_row)

    fig = go.Figure(data=go.Heatmap(
        z=z_data, x=list(range(1, len(history) + 1)), y=[f"Frame {i}" for i in range(capacity)],
        text=text_data, texttemplate="%{text}",
        colorscale=[[0, 'rgba(0,0,0,0)'], [0.001, '#0a0a15'], [1, '#00f2ff']],
        showscale=False, xgap=3, ygap=3, hoverongaps=False
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#e0e0e0', family="Roboto Mono"),
        margin=dict(t=30, b=30, l=50, r=50),
        xaxis=dict(showgrid=False, title="Time Step"),
        yaxis=dict(showgrid=False, autorange="reversed"), height=250
    )
    return fig

# =========================================================
# 4. CHART GENERATION LOGIC
# =========================================================
def render_charts(logs):
    if not logs: return None, None, None, None
    df = pd.DataFrame(logs)
    
    # 1. Bar Chart
    hits = df['hit'].sum()
    faults = len(df) - hits
    fig_bar = go.Figure(data=[
        go.Bar(name='Hits', x=['Hits'], y=[hits], marker_color='#39ff14'),
        go.Bar(name='Faults', x=['Faults'], y=[faults], marker_color='#ff00ff')
    ])
    fig_bar.update_layout(title="Hits vs Faults", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#fff'))
    
    # 2. Line Chart
    df['is_fault'] = ~df['hit']
    df['cum_faults'] = df['is_fault'].cumsum()
    fig_line = px.line(df, x='time', y='cum_faults', title="Cumulative Faults")
    fig_line.update_traces(line_color='#00f2ff', line_width=3)
    fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#fff'))
    
    # 3. Scatter Chart
    fig_scatter = px.scatter(df, x='time', y='page', color='status', 
                             color_discrete_map={"HIT": "#39ff14", "MISS (FILL)": "#00f2ff", "MISS (EVICT)": "#ff00ff"},
                             title="Access Patterns")
    fig_scatter.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#fff'))

    # 4. Gantt Chart (Using Timeline)
    gantt_data = []
    for log in logs:
        t = log['time']
        for frame_idx, page in enumerate(log['frames']):
            gantt_data.append(dict(
                Frame=f"Frame {frame_idx}", 
                Start=t-0.5, 
                Finish=t+0.5, 
                Page=str(page)
            ))
            
    if gantt_data:
        df_gantt = pd.DataFrame(gantt_data)
        fig_gantt = px.timeline(df_gantt, x_start="Start", x_end="Finish", y="Frame", color="Page", title="Frame Occupation (Gantt)")
        fig_gantt.update_yaxes(autorange="reversed")
        fig_gantt.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            font=dict(color='#fff')
        )
    else:
        fig_gantt = go.Figure()

    return fig_bar, fig_line, fig_scatter, fig_gantt

# =========================================================
# 5. MAIN APP CONTROLLER
# =========================================================

def main():
    # --- CHANGED NAME HERE TO: Simulator Algorithm ---
    st.set_page_config(layout="wide", page_title="Simulator Algorithm", page_icon="💾")
    inject_custom_css()

    st.title("💾 EFFICIENT PAGE REPLACEMENT // SIMULATOR")
    
    # --- SIDEBAR ---
    with st.sidebar:
        st.header("⚙️ KERNEL PARAMETERS")
        
        algo = st.selectbox("Algorithm Strategy", ("FIFO", "LRU", "Hybrid (EAL)"))
        frames = st.slider("RAM Frames (Capacity)", 2, 8, 3)
        
        st.divider()
        st.header("📥 INPUT DATA")

        uploaded_file = st.file_uploader("Upload Trace File (.txt/.csv)", type=['txt', 'csv'])
        
        default_ref = "7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1"
        ref_text = st.text_area("Or enter manually", default_ref, help="Comma separated integers")
        
        # Parse Input
        ref_string = []
        try:
            raw_text = ""
            if uploaded_file is not None:
                raw_text = uploaded_file.getvalue().decode("utf-8")
                st.success("File Loaded Successfully")
            else:
                raw_text = ref_text

            clean_text = raw_text.replace(",", " ").replace("\n", " ")
            ref_string = [int(x) for x in clean_text.split() if x.isdigit()]
        except Exception as e:
            st.error(f"Error parsing input: {e}")
            st.stop()
            
        eal_params = {}
        if algo == "Hybrid (EAL)":
            st.subheader("🧪 EAL FORMULA WEIGHTS")
            c1, c2 = st.columns(2)
            eal_params['alpha'] = c1.number_input("α (Freq)", value=5.0)
            eal_params['beta'] = c2.number_input("β (Energy)", value=2.0)
            eal_params['gamma'] = c1.number_input("γ (Recency)", value=2.0)
            eal_params['delta'] = c2.number_input("δ (Lookback)", value=1.0)
            eal_params['epsilon'] = st.number_input("ε (Penalty)", value=1.0)
        else:
            eal_params = {'alpha':0, 'beta':0, 'gamma':0, 'delta':0, 'epsilon':0}

        speed = st.slider("Simulation Speed (sec)", 0.1, 2.0, 0.8)
        
        st.divider()
        c_start, c_stop = st.columns(2)
        start_btn = c_start.button("▶ RUN")
        stop_btn = c_stop.button("⏹ RESET")

    # --- SESSION STATE ---
    if stop_btn:
        st.session_state.sim = None
        st.session_state.running = False
        st.rerun()

    if start_btn:
        st.session_state.sim = SimulationEngine(algo, frames, ref_string, eal_params)
        st.session_state.running = True

    if 'sim' not in st.session_state:
        st.info("System Ready. Configure parameters and press RUN.")
        st.stop()

    # --- MAIN DISPLAY ---
    col_viz, col_metrics = st.columns([1, 2])
    
    with col_viz:
        st.markdown("<h3>🧠 PHYSICAL MEMORY STATE</h3>", unsafe_allow_html=True)
        mem_placeholder = st.empty()
        st.markdown("<h3>📜 EXECUTION TRACE (HEATMAP)</h3>", unsafe_allow_html=True)
        heatmap_placeholder = st.empty()

    with col_metrics:
        st.markdown("<h3>📊 LIVE METRICS</h3>", unsafe_allow_html=True)
        metric_placeholder = st.empty()
        st.markdown("<h3>📟 KERNEL LOG</h3>", unsafe_allow_html=True)
        log_placeholder = st.empty()

    # --- ANALYTICS DASHBOARD ---
    st.markdown("---")
    st.markdown("<h2>📈 ANALYTICS DASHBOARD</h2>", unsafe_allow_html=True)
    
    # 2x2 Grid for charts
    c_g1, c_g2 = st.columns(2)
    c_g3, c_g4 = st.columns(2)
    
    chart_ph_bar = c_g1.empty()
    chart_ph_line = c_g2.empty()
    chart_ph_scat = c_g3.empty()
    chart_ph_gantt = c_g4.empty()

    # --- TABLE SECTION ---
    st.markdown("---")
    st.markdown("<h2>📋 SIMULATION DATA LOGS</h2>", unsafe_allow_html=True)
    table_placeholder = st.empty()

    # --- LOOP ---
    sim = st.session_state.sim
    
    if st.session_state.running:
        if sim.step_idx < len(sim.pages):
            step_data = sim.step()
            
            # 1. Metrics
            total_ops = sim.step_idx
            fault_rate = (sim.faults / total_ops) * 100 if total_ops > 0 else 0
            metric_html = f"""
            <div style="background:#111; padding:15px; border-radius:10px; border:1px solid #333; display:flex; justify-content:space-around;">
                <div style="text-align:center;">
                    <h2 style="color:#00f2ff !important; margin:0; border:none; background:none;">{sim.faults}</h2>
                    <div style="color:#888; font-size:0.8rem;">TOTAL FAULTS</div>
                </div>
                <div style="text-align:center;">
                    <h2 style="color:#39ff14 !important; margin:0; border:none; background:none;">{sim.hits}</h2>
                    <div style="color:#888; font-size:0.8rem;">TOTAL HITS</div>
                </div>
                <div style="text-align:center;">
                    <h2 style="color:#ff00ff !important; margin:0; border:none; background:none;">{fault_rate:.1f}%</h2>
                    <div style="color:#888; font-size:0.8rem;">FAULT RATE</div>
                </div>
            </div>
            """
            metric_placeholder.markdown(metric_html, unsafe_allow_html=True)
            
            # 2. Memory Grid
            grid_html = render_memory_grid(step_data['frames'], sim.capacity, step_data['page'], step_data['evicted'], step_data['status'])
            mem_placeholder.markdown(grid_html, unsafe_allow_html=True)
            
            # 3. Heatmap
            fig = render_heatmap(sim.history_matrix, sim.capacity)
            heatmap_placeholder.plotly_chart(fig, use_container_width=True, key=f"heat_{sim.step_idx}")
            
            # 4. Logs
            log_html = '<div class="terminal-log">'
            for log in reversed(sim.logs[-8:]):
                color_class = "log-entry-miss" if "MISS" in log['status'] else "log-entry-hit"
                icon = "❌" if "MISS" in log['status'] else "✅"
                evict_msg = f" [EVICT: {log['evicted']}]" if log['evicted'] is not None else ""
                log_html += f"""<div class="{color_class}"><span style="color:#555">t={log['time']:02d}</span> | REQ: <b>{log['page']}</b> | {icon} {log['status']} {evict_msg}</div>"""
            log_html += '</div>'
            log_placeholder.markdown(log_html, unsafe_allow_html=True)

            # 5. Charts & Table Update
            fb, fl, fs, fg = render_charts(sim.logs)
            if fb: chart_ph_bar.plotly_chart(fb, use_container_width=True)
            if fl: chart_ph_line.plotly_chart(fl, use_container_width=True)
            if fs: chart_ph_scat.plotly_chart(fs, use_container_width=True)
            if fg: chart_ph_gantt.plotly_chart(fg, use_container_width=True)
            
            # Update Table
            if sim.logs:
                df_logs = pd.DataFrame(sim.logs)
                df_logs['frames'] = df_logs['frames'].apply(lambda x: str(x))
                table_placeholder.dataframe(df_logs, use_container_width=True)

            time.sleep(speed)
            st.rerun()
            
        else:
            st.session_state.running = False
            st.success("SIMULATION COMPLETED.")
            # Final Chart Render
            fb, fl, fs, fg = render_charts(sim.logs)
            if fb: chart_ph_bar.plotly_chart(fb, use_container_width=True)
            if fl: chart_ph_line.plotly_chart(fl, use_container_width=True)
            if fs: chart_ph_scat.plotly_chart(fs, use_container_width=True)
            if fg: chart_ph_gantt.plotly_chart(fg, use_container_width=True)
            
            # Final Table Render
            if sim.logs:
                df_logs = pd.DataFrame(sim.logs)
                df_logs['frames'] = df_logs['frames'].apply(lambda x: str(x))
                table_placeholder.dataframe(df_logs, use_container_width=True)

if __name__ == "__main__":
    main()