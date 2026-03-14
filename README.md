Glyph Calculator

The Glyph Calculator is an interactive demonstration of the PFED8Y Heptaflake engine. It lets users explore all 42 glyphs that make up the system, either in their raw 8D form or as their 4D projections computed by the Octal Binomial–Modular Transform (OBMT). The projected values include familiar mathematical constants such as π, φ, e, ζ(3), and the fine-structure constant.

Each glyph is defined by three variables, a, r, and σ. The calculator makes it simple to generate any glyph by selecting these values directly. Once chosen, the application displays the glyph in both its categorical state and its computed 4D shadow. A “show math” option reveals the formulas and calculations behind the projection, allowing the user to see exactly how the engine produces each value.

The goal of the Glyph Calculator is to provide a hands-on way to understand the deterministic mechanism behind these so-called “magic numbers.” It is designed for a broad audience, from researchers to the curious public, as a tool for exploring how a finite 8D engine projects into the constants that shape our 4D reality.

Installation and Usage

Clone the repository:

git clone https://github.com/KosmoNexus/glyph_calculator.git
cd glyph_calculator

Install [uv](https://docs.astral.sh/uv/) (if you don’t have it), then sync the project and install dependencies:

uv sync

Run the calculator (Python 3.11 or later). The app is a Streamlit UI and will open in your browser:

uv run streamlit run app.py

You can then select glyphs, view raw 8D states, inspect their 4D projections, and display the mathematics behind each calculation.
