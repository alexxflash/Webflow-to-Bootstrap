Webflow to Bootstrap 5 Migrator 🚀

A robust Python automation tool designed to migrate exported Webflow projects into clean, developer-friendly Bootstrap 5 websites.

This script parses your static Webflow export, intelligently maps proprietary classes to Bootstrap equivalents, rebuilds complex DOM structures (like Navbars, Sliders, and Tabs), and swaps heavy Webflow JavaScript for lightweight alternatives.

🌟 Key Features

Smart Class Mapping: Automatically converts Webflow grid classes (w-row, w-col) and utilities to Bootstrap 5 equivalents.

Component Reconstruction: * Navbars: Converts w-nav structures to valid Bootstrap Navbars with working mobile toggles.

Sliders: Rebuilds Webflow Sliders into Bootstrap Carousels.

Tabs: Transforms Webflow Tab components into Bootstrap Nav Tabs.

Pagination: Converts CMS pagination into standard Bootstrap Pagination lists.

Interaction Handling: * Removes dependency on the proprietary webflow.js.

Automatically injects AOS (Animate On Scroll) to replace basic scroll animations.

Fixes "invisible element" bugs caused by missing Webflow interaction scripts.

Developer Experience (DX) Enhancements:

Enforces semantic tags (e.g., <nav> instead of <div>).

Adds type="button" to generic buttons to prevent form submission errors.

Ensures proper Viewport Meta tags exist for responsive behavior.

Applies native Bootstrap styling to HTML tables.

🛠️ Prerequisites

Python 3.x installed on your machine.

BeautifulSoup4 library for HTML parsing.

📦 Installation & Usage

Clone the Repository:

git clone [https://github.com/yourusername/webflow-to-bootstrap.git](https://github.com/yourusername/webflow-to-bootstrap.git)
cd webflow-to-bootstrap


Install Dependencies:

pip install beautifulsoup4


Prepare Your Files:

Export your project from Webflow (Note: You need a paid Webflow plan to export code).

Unzip the export into a folder (e.g., ./webflow_export).

Run the Migrator:

python migrate.py


Follow the Prompts:

Enter the path to your Webflow export folder.

Enter the name for your new output folder.

⚙️ How It Works

The script iterates through every HTML file in your export directory and performs the following operations:

Dependency Injection: Injects Bootstrap 5 CSS/JS and AOS library links via CDN.

Structure Transformation: Modifies the DOM tree to match Bootstrap component requirements (e.g., wrapping Navbar content in container, adding data-bs-* attributes).

Class Cleaning: Removes w- prefixes and maps them to col-, row, btn, etc., based on the CLASS_MAP configuration.

Cleanup: Strips webflow.js references to prevent console errors and conflicts.

⚠️ Limitations

While this tool automates 90% of the migration, please be aware of the following:

Static Only: This tool works on static HTML exports. It does not migrate your Webflow CMS database, E-commerce inventory, or user accounts.

Search & Forms: Webflow's native Site Search and Form Handling rely on their backend. You will need to implement 3rd-party solutions (e.g., Algolia for search, Formspree for forms).

Complex Interactions (IX2): Complex, multi-step animations created in Webflow's Interaction panel are stripped out. The tool provides AOS for basic fade/scroll effects, but complex logic must be rewritten in custom JavaScript.

Custom Layouts: If you used "Div Blocks" with manual CSS Flex/Grid properties in Webflow instead of their native Columns element, the script preserves the custom CSS but cannot convert them to Bootstrap utility classes.

📝 Configuration

You can customize the class mapping logic by editing the CLASS_MAP dictionary at the top of migrate.py:

CLASS_MAP = {
    'w-button': 'btn btn-primary',
    'w-section': 'py-5',
    # Add your own custom mappings here
}


🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

📄 License

MIT
