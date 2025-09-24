# PFED8Y Glyph Calculator

## Overview

The PFED8Y Glyph Calculator is a mathematical exploration tool that implements a systematic mapping of 42 mathematical constants (called "glyphs") through a structured coordinate system. The application maps (a, r, σ) triplets to fundamental mathematical constants including integers, transcendentals, algebraic roots, and logarithms. Built as an interactive Streamlit web application, it provides multiple views for exploring these mathematical relationships including tabular displays, interactive calculations, mathematical analysis, and batch operations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework
- **Interactive Components**: Multi-page navigation with sidebar controls
- **Visualization**: Plotly for interactive charts and mathematical plots
- **Data Display**: Pandas DataFrames for tabular data presentation
- **Mathematical Rendering**: LaTeX symbol rendering through Streamlit markdown

### Core Mathematical Engine
- **Glyph System**: 42 canonical glyphs organized into 6 categories (a=0 to a=5)
- **Coordinate Mapping**: (a, r, σ) triplet system where:
  - `a`: Category index (0-5) representing mathematical type
  - `r`: Radix parameter (1, 2, 4) for dimensional scaling
  - `σ`: Sign parameter ('+', '-') for inverse relationships
- **Mathematical Backend**: SymPy for symbolic mathematics and exact calculations
- **Expression Evaluation**: Automatic conversion between symbolic and numerical forms

### Data Architecture
- **In-Memory Storage**: Session state management for calculator persistence
- **Glyph Mapping**: Static dictionary structure mapping coordinates to mathematical constants
- **Data Export**: JSON and CSV export capabilities for batch operations
- **Numerical Precision**: Configurable precision for approximations and comparisons

### Application Structure
- **Modular Design**: Separation of mathematical logic (GlyphCalculator class) from UI (Streamlit app)
- **Session Management**: Streamlit session state for maintaining calculator instance
- **Multi-View Interface**: Four distinct views (Glyph Table, Interactive Calculator, Mathematical Analysis, Batch Operations)
- **Error Handling**: Input validation and mathematical error management

## External Dependencies

### Core Python Libraries
- **streamlit**: Web application framework for interactive UI
- **pandas**: Data manipulation and tabular display
- **sympy**: Symbolic mathematics engine for exact calculations
- **numpy**: Numerical computing support
- **plotly**: Interactive plotting and visualization (plotly.express, plotly.graph_objects, plotly.subplots)

### Standard Library Dependencies
- **json**: Data serialization for exports
- **io**: Stream handling for file operations
- **datetime**: Timestamp generation for exports
- **base64**: Data encoding for downloads

### Mathematical Constants
The system implements exact symbolic representations of:
- Fundamental constants (π, e, φ)
- Algebraic numbers (√2, √3, √5)
- Integer sequences (1, 2, 3, 4, 7, 8)
- Logarithmic values (ln(2), ln(3), ln(5))
- Inverse relationships for all constants

No external APIs or databases are required - the application is completely self-contained with all mathematical relationships defined within the codebase.