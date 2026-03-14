import streamlit as st
import pandas as pd
import sympy as sp
import plotly.express as px
import plotly.graph_objects as go
from glyph_calculator import GlyphCalculator
from plotly.subplots import make_subplots
import json
import io
from datetime import datetime
import base64
import numpy as np

# Page configuration
st.set_page_config(
    page_title="PFED8Y Glyph Calculator",
    page_icon="🔢",
    layout="wide"
)

# Initialize calculator
if 'calculator' not in st.session_state:
    st.session_state.calculator = GlyphCalculator()

calculator = st.session_state.calculator

# Title and description
st.title("🔢 PFED8Y Glyph Calculator")
st.markdown("""
This interactive calculator explores the 42 glyphs of the PFED8Y engine, mapping (a, r, σ) triplets 
to mathematical constants and their approximations through 8D finite instructions and 4D projections.
""")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Choose a view:", 
                           ["Glyph Table", "Interactive Calculator", "Mathematical Analysis", "Batch Operations"])

if page == "Glyph Table":
    st.header("📊 Complete Glyph Table")
    st.markdown("All 42 glyphs with OBMT projections:")
    
    # Add filtering controls
    st.subheader("🔍 Filters")
    col1, col2 = st.columns(2)
    
    with col1:
        # Glyph class filter
        glyph_class_options = {
            "All": None,
            "Integers (a=0)": 0,
            "Transcendentals (a=1)": 1,
            "Algebraic roots (a=2)": 2,
            "Logarithms (a=3)": 3,
            "Trigonometric (a=4)": 4,
            "Special functions (a=5)": 5,
            "Boundary (a=6)": 6
        }
        selected_class = st.selectbox("Filter by Glyph Class:", options=list(glyph_class_options.keys()))
        filter_a = glyph_class_options[selected_class]
    
    with col2:
        st.write("")  # Placeholder for future filters
    
    # Create filtered dataframe
    glyph_data = []
    for (a, r, sigma), glyph_info in calculator.get_all_glyphs().items():
        # Apply glyph class filter
        if filter_a is not None and a != filter_a:
            continue
            
        # Compute OBMT projection for this glyph
        try:
            _, obmt_value = calculator.compute_obmt_projection(a, r, sigma, n_terms=100)
            if isinstance(obmt_value, str):
                obmt_display = obmt_value  # DIVERGENT or other status
            else:
                obmt_display = f"{obmt_value:.10f}"
        except Exception as e:
            obmt_display = f"ERROR: {str(e)}"
        
        glyph_data.append({
            'k': glyph_info['k'],
            'a': a,
            'r': r,
            'σ': sigma,
            'Symbol': glyph_info['symbol'],
            'Role': glyph_info['role'],
            'Value': float(glyph_info['sympy_expr'].n(10)) if glyph_info['sympy_expr'].is_real else "Complex",
            'Post OBMT Calculated value': obmt_display
        })
    
    df = pd.DataFrame(glyph_data).sort_values('k')
    
    # Display filtered results
    st.dataframe(df, width='stretch')

elif page == "Interactive Calculator":
    st.header("🧮 Interactive Glyph Calculator")
    
    # Input form
    st.subheader("Input Parameters")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        a = st.selectbox("Select a:", options=list(range(7)), help="Parameter a (0-6)")
    
    with col2:
        r = st.selectbox("Select r:", options=[1, 2, 4], help="Parameter r (1, 2, or 4)")
    
    with col3:
        sigma = st.selectbox("Select σ:", options=['+', '-'], help="Parameter σ (+ or -)")
    
    with col4:
        n_terms = st.slider("Terms for approximation:", min_value=5, max_value=50, value=10, 
                           help="Number of terms for series approximations")
    
    # Validate and calculate
    if calculator.validate_parameters(a, r, sigma):
        glyph = calculator.get_glyph(a, r, sigma)
        
        if glyph is not None:
            # Display glyph information
            st.subheader(f"Glyph k={glyph['k']}: {glyph['symbol']}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Parameters:** (a={a}, r={r}, σ={sigma})")
                st.write(f"**Role:** {glyph['role']}")
                st.write(f"**Mathematical Expression:**")
                symbol_display = str(glyph['symbol']).replace('\\', '\\\\')
                st.latex(symbol_display)
                
                # Numerical value
                try:
                    numerical_value = float(glyph['sympy_expr'].n(12))
                    st.write(f"**Numerical Value:** {numerical_value:.10f}")
                except Exception:
                    st.write(f"**Numerical Value:** {glyph['sympy_expr']}")
                
                # Post OBMT Calculated value
                try:
                    _, obmt_value = calculator.compute_obmt_projection(a, r, sigma, n_terms=100)
                    if isinstance(obmt_value, str):
                        obmt_display = obmt_value  # DIVERGENT or other status
                    else:
                        obmt_display = f"{obmt_value:.10f}"
                    st.write(f"**Post OBMT Calculated Value:** {obmt_display}")
                except Exception as e:
                    st.write(f"**Post OBMT Calculated Value:** ERROR: {str(e)}")
            
            with col2:
                # Fano line visualization
                fano_line = calculator.get_fano_line(a)
                st.write(f"**Fano Line L({a}):** {fano_line}")
                
                # Create a simple visualization of the Fano line
                fig = go.Figure()
                angles = [i * 360 / 7 for i in range(7)]
                x_coords = [sp.cos(sp.rad(angle)) for angle in angles]
                y_coords = [sp.sin(sp.rad(angle)) for angle in angles]
                
                # All points
                fig.add_trace(go.Scatter(
                    x=[float(x) for x in x_coords], 
                    y=[float(y) for y in y_coords],
                    mode='markers+text',
                    text=[str(i) for i in range(7)],
                    textposition="middle center",
                    marker=dict(size=20, color='lightblue'),
                    name='All points'
                ))
                
                # Fano line points
                fano_x = [float(x_coords[i]) for i in fano_line]
                fano_y = [float(y_coords[i]) for i in fano_line]
                fig.add_trace(go.Scatter(
                    x=fano_x, y=fano_y,
                    mode='markers+lines',
                    marker=dict(size=25, color='red'),
                    line=dict(color='red', width=2),
                    name=f'Fano Line L({a})'
                ))
                
                fig.update_layout(
                    title=f"Fano Line L({a}) = {{{', '.join(map(str, fano_line))}}}",
                    showlegend=False,
                    width=400, height=400,
                    xaxis=dict(range=[-1.5, 1.5], showgrid=False),
                    yaxis=dict(range=[-1.5, 1.5], showgrid=False)
                )
                
                st.plotly_chart(fig, width="stretch")
            
            # Calculations
            st.subheader("Step-by-Step Calculations")
            
            tab1, tab2 = st.tabs(["8D Finite Instruction", "4D Projection (OBMT)"])
            
            with tab1:
                st.write("**8D Calculation:**")
                steps_8d = calculator.compute_8d_value(a, r, sigma)
                for step in steps_8d:
                    if step.startswith("Step-by-step") or step.startswith("Final"):
                        st.write(f"**{step}**")
                    else:
                        st.write(step)
            
            with tab2:
                st.write("**4D Projection via OBMT (Octal Binomial–Modular Transform):**")
                st.markdown("*This shows the projection from 8D finite instructions to 4D continuous values using the OBMT formula from the PFED8Y paper.*")
                
                # Display the OBMT calculation steps
                steps_obmt, obmt_result = calculator.compute_obmt_projection(a, r, sigma, n_terms=8)
                
                # Create expandable sections for clarity
                with st.expander("📖 OBMT Theory", expanded=False):
                    st.markdown("""
                    The **Octal Binomial–Modular Transform (OBMT)** projects 8D glyphs to 4D values using:
                    
                    $$V_{4D} = B_8(G_{a,r,\\sigma}) = C_\\sigma \\prod_{n=1}^{\\infty} \\frac{\\sum_{k \\in K_H^{(a,r)}} \\binom{2n}{k} \\bmod 8}{\\sum_{k \\in K_F^{(a,r)}} \\binom{2n}{k} \\bmod 8}$$
                    
                    Where:
                    - **a**: Fano line index (category selector)
                    - **r ∈ {1,2,4}**: Frobenius stride (routing increment) 
                    - **σ ∈ {±1}**: Orientation bit (CW/CCW parity)
                    - **Cσ**: Spinorial prefactor determined by σ
                    - **K_H, K_F**: Index sets derived from Fano plane geometry
                    """)
                
                with st.expander("🔢 Step-by-Step OBMT Calculation", expanded=True):
                    for step in steps_obmt:
                        if any(keyword in step for keyword in ["Final OBMT", "Spinorial prefactor"]):
                            st.write(f"**{step}**")
                        elif step.startswith("n="):
                            st.code(step, language=None)
                        else:
                            st.write(step)
                
                # Also show original 4D projection for comparison
                st.write("**Traditional 4D Approximation (for comparison):**")
                steps_4d = calculator.compute_4d_projection(glyph, n_terms)
                with st.expander("📐 Traditional Series Approximation", expanded=False):
                    for step in steps_4d:
                        if "V_{4D}" in step or "C_\\sigma" in step:
                            st.latex(step)
                        elif step.startswith("Step-by-step"):
                            st.write(f"**{step}**")
                        else:
                            st.write(step)
            
            # Export section for individual glyph calculations
            st.subheader("💾 Export Glyph Calculation")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Export glyph data as JSON
                glyph_export_data = {
                    'glyph_id': glyph['k'],
                    'parameters': {'a': a, 'r': r, 'sigma': sigma},
                    'symbol': glyph['symbol'],
                    'role': glyph['role'],
                    'mathematical_expression': str(glyph['sympy_expr']),
                    'numerical_value': float(glyph['sympy_expr'].n(15)) if glyph['sympy_expr'].is_real else str(glyph['sympy_expr']),
                    'fano_line': calculator.get_fano_line(a),
                    'calculations': {
                        '8d_steps': steps_8d,
                        '4d_steps': steps_4d
                    },
                    'timestamp': datetime.now().isoformat()
                }
                
                glyph_json = json.dumps(glyph_export_data, indent=2, default=str)
                st.download_button(
                    label="📋 Glyph Data (JSON)",
                    data=glyph_json,
                    file_name=f"glyph_k{glyph['k']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            with col2:
                # Export calculation steps as text report
                report_text = (
                    "PFED8Y Glyph Calculator - Detailed Report\n" +
                    "=" * 50 + "\n\n" +
                    "Glyph Information:\n" +
                    f"- ID (k): {glyph['k']}\n" +
                    f"- Symbol: {glyph['symbol']}\n" +
                    f"- Parameters: (a={a}, r={r}, σ={sigma})\n" +
                    f"- Role: {glyph['role']}\n" +
                    f"- Mathematical Expression: {glyph['sympy_expr']}\n" +
                    f"- Numerical Value: {float(glyph['sympy_expr'].n(15)) if glyph['sympy_expr'].is_real else str(glyph['sympy_expr'])}\n\n" +
                    f"Fano Line L({a}): {calculator.get_fano_line(a)}\n\n" +
                    "8D Finite Instruction Calculation:\n" +
                    "-" * 40 + "\n" +
                    "".join([step + "\n" for step in steps_8d]) + "\n" +
                    "4D Projection via OBMT:\n" +
                    "-" * 25 + "\n" +
                    "".join([step + "\n" for step in steps_4d]) + "\n" +
                    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                )
                
                st.download_button(
                    label="📝 Calculation Report",
                    data=report_text,
                    file_name=f"glyph_k{glyph['k']}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
            
            with col3:
                # Export Fano line visualization as HTML
                fano_fig_html = fig.to_html(include_plotlyjs='cdn')
                st.download_button(
                    label="🌐 Fano Diagram (HTML)",
                    data=fano_fig_html,
                    file_name=f"fano_line_a{a}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                    mime="text/html"
                )
        else:
            st.error("Invalid glyph parameters!")
    else:
        st.error("Please select valid parameters: a (0-6), r (1,2,4), σ (+,-)")

elif page == "Mathematical Analysis":
    st.header("📈 Mathematical Analysis")
    
    # Analysis options
    analysis_type = st.selectbox("Choose analysis type:", 
                                ["Convergence Visualization", "Parameter Space Exploration", "Glyph Relationships"])
    
    if analysis_type == "Convergence Visualization":
        st.subheader("Series Convergence Analysis")
        
        # Select a transcendental for analysis
        transcendental_glyphs = {
            'π (Wallis Product)': ((1, 4, '+'), 'pi'),
            'φ (Fibonacci Ratios)': ((1, 1, '+'), 'phi'),
            'e (Taylor Series)': ((1, 2, '+'), 'e'),
            'ζ(3) (Apéry Series)': ((5, 4, '+'), 'zeta')
        }
        
        selected = st.selectbox("Select transcendental:", list(transcendental_glyphs.keys()))
        max_terms = st.slider("Maximum terms:", min_value=10, max_value=100, value=30)
        
        if selected:
            params, series_type = transcendental_glyphs[selected]
            glyph = calculator.get_glyph(*params)
            
            # Generate convergence data
            terms_range = list(range(5, max_terms + 1, 2))
            approximations = []
            
            for n in terms_range:
                if series_type == 'pi':
                    _, approx = calculator.compute_wallis_partial(n)
                    # Wallis gives π/2, so multiply by 2
                    approximations.append(float(sp.N(2 * approx, 10)))
                elif series_type == 'phi':
                    _, approx = calculator.compute_fibonacci_ratios(n)
                    approximations.append(float(sp.N(approx, 10)))
                elif series_type == 'e':
                    _, approx = calculator.compute_taylor_e(n)
                    approximations.append(float(sp.N(approx, 10)))
                elif series_type == 'zeta':
                    _, approx = calculator.compute_apery_partial(n)
                    approximations.append(float(sp.N(approx, 10)))
            
            # True value  
            if glyph is not None:
                true_value = float(glyph['sympy_expr'].n(15))
            else:
                st.error("Glyph not found")
                st.stop()
            
            # Create enhanced convergence plot with interactivity
            fig = go.Figure()
            
            # Add approximation trace with enhanced tooltips
            fig.add_trace(go.Scatter(
                x=terms_range,
                y=approximations,
                mode='lines+markers',
                name='Series Approximation',
                line=dict(color='blue', width=3),
                marker=dict(size=8, symbol='circle'),
                hovertemplate=(
                    "<b>Term %{x}</b><br>"
                    "Approximation: %{y:.10f}<br>"
                    "Error: %{customdata:.2e}<br>"
                    "<extra></extra>"
                ),
                customdata=[abs(approx - true_value) for approx in approximations]
            ))
            
            # Add true value line with annotation
            fig.add_hline(
                y=true_value,
                line_dash="dash",
                line_color="red",
                line_width=2,
                annotation_text=f"True Value: {true_value:.10f}",
                annotation_position="top right"
            )
            
            # Add convergence zone highlighting
            convergence_threshold = abs(true_value) * 0.001  # 0.1% error
            fig.add_hrect(
                y0=true_value - convergence_threshold,
                y1=true_value + convergence_threshold,
                fillcolor="green",
                opacity=0.1,
                layer="below",
                line_width=0,
                annotation_text="Convergence Zone (±0.1%)",
                annotation_position="bottom right"
            )
            
            fig.update_layout(
                title=dict(
                    text=f"Interactive Convergence Analysis: {selected}",
                    font=dict(size=16, color='darkblue')
                ),
                xaxis=dict(
                    title="Number of Terms",
                    showgrid=True,
                    gridwidth=1,
                    gridcolor='lightgray',
                    zeroline=False
                ),
                yaxis=dict(
                    title="Approximation Value",
                    showgrid=True,
                    gridwidth=1,
                    gridcolor='lightgray',
                    zeroline=False
                ),
                width=900, height=550,
                hovermode='x unified',
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                plot_bgcolor='white',
                paper_bgcolor='white'
            )
            
            # Enable zoom, pan, and selection tools
            fig.update_layout(
                dragmode='zoom',
                selectdirection='diagonal'
            )
            
            st.plotly_chart(fig, width="stretch")
            
            # Enhanced error analysis with multiple metrics
            errors = [abs(approx - true_value) for approx in approximations]
            relative_errors = [abs(approx - true_value) / abs(true_value) for approx in approximations]
            
            # Create subplot for error analysis
            
            fig_error = make_subplots(
                rows=2, cols=1,
                subplot_titles=('Absolute Error (Log Scale)', 'Relative Error (%)'),
                vertical_spacing=0.12,
                row_heights=[0.6, 0.4]
            )
            
            # Absolute error plot
            fig_error.add_trace(go.Scatter(
                x=terms_range,
                y=errors,
                mode='lines+markers',
                name='Absolute Error',
                line=dict(color='orange', width=3),
                marker=dict(size=6),
                hovertemplate=(
                    "<b>Term %{x}</b><br>"
                    "Absolute Error: %{y:.2e}<br>"
                    "<extra></extra>"
                )
            ), row=1, col=1)
            
            # Relative error plot
            fig_error.add_trace(go.Scatter(
                x=terms_range,
                y=[err * 100 for err in relative_errors],
                mode='lines+markers',
                name='Relative Error (%)',
                line=dict(color='red', width=3),
                marker=dict(size=6),
                hovertemplate=(
                    "<b>Term %{x}</b><br>"
                    "Relative Error: %{y:.4f}%<br>"
                    "<extra></extra>"
                ),
                showlegend=False
            ), row=2, col=1)
            
            # Add convergence target lines
            fig_error.add_hline(
                y=abs(true_value) * 0.001,  # 0.1% threshold
                line_dash="dash",
                line_color="green",
                row=1, col=1,
                annotation_text="0.1% threshold"
            )
            
            fig_error.add_hline(
                y=0.1,  # 0.1% relative error
                line_dash="dash",
                line_color="green",
                row=2, col=1,
                annotation_text="0.1% target"
            )
            
            fig_error.update_layout(
                title=dict(
                    text=f"Enhanced Error Analysis: {selected}",
                    font=dict(size=16, color='darkred')
                ),
                width=900, height=600,
                hovermode='x unified',
                plot_bgcolor='white',
                paper_bgcolor='white'
            )
            
            fig_error.update_yaxes(type="log", title_text="Absolute Error", row=1, col=1)
            fig_error.update_yaxes(title_text="Relative Error (%)", row=2, col=1)
            fig_error.update_xaxes(title_text="Number of Terms", row=2, col=1)
            
            st.plotly_chart(fig_error, width="stretch")
            
            # Export convergence analysis data
            st.subheader("📊 Export Convergence Analysis")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Export convergence data as CSV
                convergence_df = pd.DataFrame({
                    'Terms': terms_range,
                    'Approximation': approximations,
                    'True_Value': [true_value] * len(terms_range),
                    'Absolute_Error': errors,
                    'Relative_Error_Percent': [err * 100 for err in relative_errors]
                })
                
                csv_convergence = convergence_df.to_csv(index=False)
                st.download_button(
                    label="📈 Convergence CSV",
                    data=csv_convergence,
                    file_name=f"{selected.lower().replace(' ', '_')}_convergence_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            
            with col2:
                # Export plot as HTML
                fig_html = fig.to_html(include_plotlyjs='cdn')
                st.download_button(
                    label="📊 Interactive Plot",
                    data=fig_html,
                    file_name=f"{selected.lower().replace(' ', '_')}_plot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                    mime="text/html"
                )
            
            with col3:
                # Export detailed analysis report
                report_data = {
                    'analysis_type': 'convergence_visualization',
                    'mathematical_constant': selected,
                    'timestamp': datetime.now().isoformat(),
                    'parameters': {
                        'max_terms': max_terms,
                        'true_value': true_value,
                        'convergence_threshold': abs(true_value) * 0.001
                    },
                    'results': {
                        'final_approximation': approximations[-1],
                        'final_error': errors[-1],
                        'final_relative_error_percent': relative_errors[-1] * 100,
                        'convergence_achieved': errors[-1] < abs(true_value) * 0.001
                    },
                    'series_data': {
                        'terms': terms_range,
                        'approximations': approximations,
                        'errors': errors
                    }
                }
                
                report_json = json.dumps(report_data, indent=2, default=str)
                st.download_button(
                    label="📋 Analysis Report",
                    data=report_json,
                    file_name=f"{selected.lower().replace(' ', '_')}_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    elif analysis_type == "Parameter Space Exploration":
        st.subheader("Glyph Distribution Analysis")
        
        # Create 3D visualization of parameter space
        glyph_data = []
        for (a, r, sigma), glyph_info in calculator.get_all_glyphs().items():
            sigma_num = 1 if sigma == '+' else -1
            try:
                value = float(glyph_info['sympy_expr'].n(6))
            except Exception:
                value = 0  # For complex or undefined values
            
            glyph_data.append({
                'a': a,
                'r': r,
                'sigma': sigma_num,
                'k': glyph_info['k'],
                'value': value,
                'symbol': glyph_info['symbol'],
                'role': glyph_info['role']
            })
        
        df = pd.DataFrame(glyph_data)
        
        # 3D scatter plot
        fig = px.scatter_3d(df, x='a', y='r', z='sigma',
                           size='value', color='value',
                           hover_data=['k', 'symbol', 'role'],
                           title="Glyph Distribution in (a, r, σ) Space",
                           labels={'sigma': 'σ (±1)'})
        
        fig.update_layout(width=800, height=600)
        st.plotly_chart(fig, width="stretch")
        
        # Value distribution
        fig_hist = px.histogram(df, x='value', nbins=20, 
                               title="Distribution of Glyph Values")
        st.plotly_chart(fig_hist, width="stretch")
    
    elif analysis_type == "Glyph Relationships":
        st.subheader("🤝 Enhanced Glyph Comparison Tools")
        
        # Create tabbed interface for different comparison modes
        tab1, tab2, tab3 = st.tabs(["Side-by-Side Comparison", "Bulk Analysis", "Mathematical Relationships"])
        
        with tab1:
            st.write("**Compare Two Glyphs in Detail**")
            
            # Select two glyphs for comparison
            glyph_options = {}
            for (a, r, sigma), glyph_info in calculator.get_all_glyphs().items():
                key = f"k={glyph_info['k']}: {glyph_info['symbol']} (a={a}, r={r}, σ={sigma})"
                glyph_options[key] = (a, r, sigma)
            
            col1, col2 = st.columns(2)
            with col1:
                glyph1_key = st.selectbox("First Glyph:", list(glyph_options.keys()), key="glyph1")
            with col2:
                glyph2_key = st.selectbox("Second Glyph:", list(glyph_options.keys()), key="glyph2")
        
            # Side-by-side detailed comparison
            if glyph1_key and glyph2_key and glyph1_key != glyph2_key:
                glyph1 = calculator.get_glyph(*glyph_options[glyph1_key])
                glyph2 = calculator.get_glyph(*glyph_options[glyph2_key])
                
                if glyph1 is not None and glyph2 is not None:
                    # Create side-by-side comparison layout
                    st.subheader("🎆 Detailed Side-by-Side Comparison")
                    
                    col1, col2, col3 = st.columns([1, 1, 1])
                    
                    with col1:
                        st.write("**First Glyph**")
                        st.info(f"k={glyph1['k']}: {glyph1['symbol']}")
                        st.write(f"**Parameters:** (a={glyph_options[glyph1_key][0]}, r={glyph_options[glyph1_key][1]}, σ={glyph_options[glyph1_key][2]})")
                        st.write(f"**Role:** {glyph1['role']}")
                        st.latex(glyph1['symbol'])
                        try:
                            val1 = float(glyph1['sympy_expr'].n(15))
                            st.metric("Numerical Value", f"{val1:.10f}")
                        except Exception:
                            st.write(f"**Value:** {glyph1['sympy_expr']}")
                    
                    with col2:
                        st.write("**Second Glyph**")
                        st.success(f"k={glyph2['k']}: {glyph2['symbol']}")
                        st.write(f"**Parameters:** (a={glyph_options[glyph2_key][0]}, r={glyph_options[glyph2_key][1]}, σ={glyph_options[glyph2_key][2]})")
                        st.write(f"**Role:** {glyph2['role']}")
                        st.latex(glyph2['symbol'])
                        try:
                            val2 = float(glyph2['sympy_expr'].n(15))
                            st.metric("Numerical Value", f"{val2:.10f}")
                        except Exception:
                            st.write(f"**Value:** {glyph2['sympy_expr']}")
                    
                    with col3:
                        st.write("**Comparison Metrics**")
                        try:
                            val1 = float(glyph1['sympy_expr'].n(15))
                            val2 = float(glyph2['sympy_expr'].n(15))
                            
                            ratio = val1 / val2 if val2 != 0 else float('inf')
                            st.metric("Ratio (1/2)", f"{ratio:.6f}")
                            st.metric("Sum", f"{val1 + val2:.8f}")
                            st.metric("Difference", f"{abs(val1 - val2):.8f}")
                            st.metric("Product", f"{val1 * val2:.8f}")
                            
                            if val1 > 0 and val2 > 0:
                                geom_mean = (val1 * val2) ** 0.5
                                st.metric("Geometric Mean", f"{geom_mean:.8f}")
                            
                        except Exception as e:
                            st.error(f"Could not compute metrics: {e}")
        
        with tab2:
            st.write("**Analyze Multiple Glyphs at Once**")
            
            # Multi-select for bulk analysis
            selected_glyphs = st.multiselect(
                "Select glyphs for bulk analysis:",
                options=list(glyph_options.keys()),
                default=list(glyph_options.keys())[:5],
                help="Select multiple glyphs to analyze their relationships"
            )
            
            if len(selected_glyphs) >= 2:
                # Create comparison matrix
                selected_data = []
                for glyph_key in selected_glyphs:
                    glyph = calculator.get_glyph(*glyph_options[glyph_key])
                    if glyph:
                        try:
                            value = float(glyph['sympy_expr'].n(10))
                        except Exception:
                            value = 0
                        
                        selected_data.append({
                            'k': glyph['k'],
                            'symbol': glyph['symbol'],
                            'value': value,
                            'role': glyph['role'],
                            'parameters': f"({glyph_options[glyph_key][0]}, {glyph_options[glyph_key][1]}, {glyph_options[glyph_key][2]})"
                        })
                
                if selected_data:
                    comparison_df = pd.DataFrame(selected_data)
                    
                    # Display comparison table
                    st.subheader("📉 Bulk Glyph Analysis")
                    st.dataframe(comparison_df, width="stretch")
                    
                    # Statistical analysis
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📊 Statistical Summary")
                        numeric_values = [item['value'] for item in selected_data if isinstance(item['value'], (int, float)) and item['value'] != 0]
                        
                        if numeric_values:
                            stats_df = pd.DataFrame({
                                'Statistic': ['Count', 'Mean', 'Median', 'Std Dev', 'Min', 'Max', 'Range'],
                                'Value': [
                                    len(numeric_values),
                                    f"{np.mean(numeric_values):.6f}",
                                    f"{np.median(numeric_values):.6f}",
                                    f"{np.std(numeric_values):.6f}",
                                    f"{min(numeric_values):.6f}",
                                    f"{max(numeric_values):.6f}",
                                    f"{max(numeric_values) - min(numeric_values):.6f}"
                                ]
                            })
                            st.dataframe(stats_df, width="stretch")
                    
                    with col2:
                        # Create distribution plot
                        if len(numeric_values) > 1:
                            fig_dist = px.histogram(
                                x=numeric_values,
                                nbins=min(10, len(numeric_values)),
                                title="Value Distribution",
                                labels={'x': 'Glyph Values', 'y': 'Frequency'}
                            )
                            st.plotly_chart(fig_dist, width="stretch")
        
        with tab3:
            st.write("**Explore Mathematical Relationships**")
            
            # Quick relationship finder
            col1, col2 = st.columns(2)
            with col1:
                glyph1_key = st.selectbox("First Glyph:", list(glyph_options.keys()), key="rel_glyph1")
            with col2:
                glyph2_key = st.selectbox("Second Glyph:", list(glyph_options.keys()), key="rel_glyph2")
            
            if glyph1_key and glyph2_key and glyph1_key != glyph2_key:
                glyph1 = calculator.get_glyph(*glyph_options[glyph1_key])
                glyph2 = calculator.get_glyph(*glyph_options[glyph2_key])
            
            # Calculate relationship metrics
            if glyph1 is not None and glyph2 is not None:
                try:
                    val1 = float(glyph1['sympy_expr'].n(15))
                    val2 = float(glyph2['sympy_expr'].n(15))
                    
                    st.write("**Numerical Comparison:**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Glyph 1 Value", f"{val1:.8f}")
                    with col2:
                        st.metric("Glyph 2 Value", f"{val2:.8f}")
                    with col3:
                        ratio = val1 / val2 if val2 != 0 else float('inf')
                        st.metric("Ratio (1/2)", f"{ratio:.6f}")
                    
                    # Mathematical operations
                    st.write("**Mathematical Operations:**")
                    operations = {
                        "Sum": val1 + val2,
                        "Difference": abs(val1 - val2),
                        "Product": val1 * val2,
                        "Geometric Mean": (val1 * val2) ** 0.5 if val1 > 0 and val2 > 0 else "N/A"
                    }
                    
                    for op, result in operations.items():
                        if isinstance(result, (int, float)):
                            st.write(f"- **{op}:** {result:.8f}")
                        else:
                            st.write(f"- **{op}:** {result}")
                            
                    # Export comparison data
                    st.subheader("📄 Export Comparison")
                    
                    comparison_data = {
                        'comparison_type': 'glyph_relationship_analysis',
                        'timestamp': datetime.now().isoformat(),
                        'glyph_1': {
                            'k': glyph1['k'],
                            'symbol': glyph1['symbol'],
                            'parameters': glyph_options[glyph1_key],
                            'value': val1,
                            'role': glyph1['role']
                        },
                        'glyph_2': {
                            'k': glyph2['k'],
                            'symbol': glyph2['symbol'],
                            'parameters': glyph_options[glyph2_key],
                            'value': val2,
                            'role': glyph2['role']
                        },
                        'relationships': {
                            'ratio_1_to_2': ratio,
                            'sum': val1 + val2,
                            'difference': abs(val1 - val2),
                            'product': val1 * val2,
                            'geometric_mean': (val1 * val2) ** 0.5 if val1 > 0 and val2 > 0 else None
                        }
                    }
                    
                    comparison_json = json.dumps(comparison_data, indent=2, default=str)
                    st.download_button(
                        label="📊 Download Comparison",
                        data=comparison_json,
                        file_name=f"glyph_comparison_k{glyph1['k']}_k{glyph2['k']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                    
                except Exception as e:
                    st.error(f"Could not perform numerical comparison: {e}")
            else:
                st.error("One or both glyphs not found")

elif page == "Batch Operations":
    st.header("⚡ Batch Glyph Operations")
    st.markdown("Process multiple glyphs simultaneously for comprehensive analysis and bulk operations.")
    
    # Create tabs for different batch operations
    tab1, tab2, tab3 = st.tabs(["Bulk Calculation", "Parameter Sweep", "Export All"])
    
    with tab1:
        st.subheader("🔢 Bulk Glyph Calculations")
        
        # Parameter range selection
        col1, col2, col3 = st.columns(3)
        
        with col1:
            a_range = st.multiselect("Select 'a' values:", options=list(range(7)), default=list(range(7)))
        
        with col2:
            r_range = st.multiselect("Select 'r' values:", options=[1, 2, 4], default=[1, 2, 4])
        
        with col3:
            sigma_range = st.multiselect("Select 'σ' values:", options=['+', '-'], default=['+', '-'])
        
        # Additional options
        col1, col2 = st.columns(2)
        with col1:
            include_8d = st.checkbox("Include 8D calculations", value=True)
            include_4d = st.checkbox("Include 4D projections", value=False)
        
        with col2:
            n_terms_batch = st.slider("Terms for 4D approximations:", min_value=5, max_value=20, value=10)
        
        # Execute batch calculation
        if st.button("🚀 Execute Batch Calculation") and a_range and r_range and sigma_range:
            batch_results = []
            progress_bar = st.progress(0)
            
            total_combinations = len(a_range) * len(r_range) * len(sigma_range)
            current = 0
            
            for a in a_range:
                for r in r_range:
                    for sigma in sigma_range:
                        glyph = calculator.get_glyph(a, r, sigma)
                        if glyph:
                            result = {
                                'a': a, 'r': r, 'sigma': sigma,
                                'k': glyph['k'],
                                'symbol': glyph['symbol'],
                                'role': glyph['role'],
                                'numerical_value': float(glyph['sympy_expr'].n(10)) if glyph['sympy_expr'].is_real else str(glyph['sympy_expr'])
                            }
                            
                            if include_8d:
                                result['8d_steps'] = calculator.compute_8d_value(a, r, sigma)
                            
                            if include_4d:
                                result['4d_steps'] = calculator.compute_4d_projection(glyph, n_terms_batch)
                            
                            batch_results.append(result)
                        
                        current += 1
                        progress_bar.progress(current / total_combinations)
            
            # Display results
            st.success(f"Completed batch calculation for {len(batch_results)} glyphs!")
            
            # Convert to DataFrame for display
            display_df = pd.DataFrame([{
                'k': r['k'],
                'Parameters': f"({r['a']}, {r['r']}, {r['sigma']})",
                'Symbol': r['symbol'],
                'Value': r['numerical_value'],
                'Role': r['role']
            } for r in batch_results])
            
            st.dataframe(display_df, width="stretch")
            
            # Export batch results
            batch_json = json.dumps(batch_results, indent=2, default=str)
            st.download_button(
                label="📥 Download Batch Results (JSON)",
                data=batch_json,
                file_name=f"pfed8y_batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with tab2:
        st.subheader("🔍 Parameter Space Sweep")
        
        # Systematic exploration of parameter space
        st.write("Systematically explore all combinations of (a, r, σ) parameters:")
        
        sweep_type = st.selectbox("Sweep type:", ["Full Parameter Space", "Custom Range", "Category Focus"])
        
        if sweep_type == "Full Parameter Space":
            if st.button("🌐 Analyze Complete Parameter Space"):
                all_glyphs = []
                for (a, r, sigma), glyph_info in calculator.get_all_glyphs().items():
                    try:
                        value = float(glyph_info['sympy_expr'].n(8))
                    except Exception:
                        value = 0
                    
                    all_glyphs.append({
                        'a': a, 'r': r, 'sigma': sigma,
                        'k': glyph_info['k'],
                        'symbol': glyph_info['symbol'],
                        'value': value,
                        'role': glyph_info['role']
                    })
                
                sweep_df = pd.DataFrame(all_glyphs)
                
                # Parameter space analysis
                st.subheader("📊 Parameter Space Analysis")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Distribution by parameter a
                    fig_a = px.box(sweep_df, x='a', y='value', title="Value Distribution by Parameter 'a'")
                    st.plotly_chart(fig_a, width="stretch")
                
                with col2:
                    # Distribution by parameter r
                    fig_r = px.box(sweep_df, x='r', y='value', title="Value Distribution by Parameter 'r'")
                    st.plotly_chart(fig_r, width="stretch")
                
                # 3D parameter space visualization
                fig_3d = px.scatter_3d(
                    sweep_df, x='a', y='r', z='value',
                    color='sigma', size='value',
                    hover_data=['k', 'symbol'],
                    title="Complete Parameter Space Visualization"
                )
                st.plotly_chart(fig_3d, width="stretch")
    
    with tab3:
        st.subheader("📦 Export Complete Dataset")
        
        export_options = st.multiselect(
            "Select export components:",
            ["Basic Glyph Data", "8D Calculations", "4D Projections", "Mathematical Relationships"],
            default=["Basic Glyph Data"]
        )
        
        if st.button("📤 Generate Complete Export"):
            complete_export = {
                'metadata': {
                    'export_timestamp': datetime.now().isoformat(),
                    'total_glyphs': 42,
                    'pfed8y_version': '1.0',
                    'components_included': export_options
                },
                'glyphs': {}
            }
            
            for (a, r, sigma), glyph_info in calculator.get_all_glyphs().items():
                glyph_key = f"k{glyph_info['k']}"
                
                glyph_export = {
                    'id': glyph_info['k'],
                    'parameters': {'a': a, 'r': r, 'sigma': sigma},
                    'symbol': glyph_info['symbol'],
                    'role': glyph_info['role'],
                    'mathematical_expression': str(glyph_info['sympy_expr']),
                    'numerical_value': float(glyph_info['sympy_expr'].n(15)) if glyph_info['sympy_expr'].is_real else str(glyph_info['sympy_expr'])
                }
                
                if "8D Calculations" in export_options:
                    glyph_export['8d_calculation'] = calculator.compute_8d_value(a, r, sigma)
                
                if "4D Projections" in export_options:
                    glyph_export['4d_projection'] = calculator.compute_4d_projection(glyph_info, 10)
                
                complete_export['glyphs'][glyph_key] = glyph_export
            
            # Create downloadable export
            export_json = json.dumps(complete_export, indent=2, default=str)
            
            st.success("✅ Complete dataset export generated!")
            st.info(f"Export size: {len(export_json)} characters, {len(complete_export['glyphs'])} glyphs")
            
            st.download_button(
                label="🗂️ Download Complete Dataset",
                data=export_json,
                file_name=f"pfed8y_complete_dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

# Footer
st.markdown("---")
st.markdown("**PFED8Y Glyph Calculator** - Exploring mathematical constants through finite geometries")
