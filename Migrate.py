import os
import shutil
import sys
import time
import re

# Dependency Check
try:
    from bs4 import BeautifulSoup
except ImportError:
    print("\n❌ Error: The required library 'beautifulsoup4' is not installed.")
    print("👉 To fix this, run the following command in your terminal:\n")
    print("    pip install beautifulsoup4\n")
    sys.exit(1)

# ==========================================
# CONFIGURATION
# ==========================================

# Bootstrap 5 CDN Links
BOOTSTRAP_CSS = '<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">'
BOOTSTRAP_JS = '<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>'

# AOS (Animate On Scroll) CDN Links
AOS_CSS = '<link href="https://unpkg.com/aos@2.3.1/dist/aos.css" rel="stylesheet">'
AOS_JS = '<script src="https://unpkg.com/aos@2.3.1/dist/aos.js"></script>'
AOS_INIT = '<script>AOS.init();</script>'

# Class Mappings (Webflow Class -> Bootstrap Class)
CLASS_MAP = {
    # Layout
    'w-container': 'container',
    'w-row': 'row',
    'w-col': 'col',
    'w-section': 'py-5',
    
    # Typography & Elements
    'w-button': 'btn btn-primary',
    'w-blockquote': 'blockquote border-start border-4 ps-3', # Better quote styling
    
    # Navbar specific mappings
    'w-nav': 'navbar navbar-expand-lg navbar-light bg-light',
    'w-nav-menu': 'collapse navbar-collapse', 
    'w-nav-link': 'nav-link',
    'w-nav-brand': 'navbar-brand',
    'w-nav-button': 'navbar-toggler',
    
    # Form specific mappings
    'w-form': '',
    'w-input': 'form-control mb-3',
    'w-select': 'form-select mb-3',
    'w-button': 'btn btn-primary',
    'w-checkbox-input': 'form-check-input',
    
    # Utilities
    'w-hidden-main': 'd-none d-md-block',
    'w-hidden-medium': 'd-none d-sm-block d-md-none',
    'w-hidden-small': 'd-none d-block d-sm-none',
    'w-hidden-tiny': 'd-none',
    
    # CMS/Dynamic specific (Visual mapping only)
    'w-dyn-empty': 'd-none', # Hide empty states by default
}

# ==========================================
# UTILS & LOGGING
# ==========================================

def print_progress_bar(iteration, total, prefix='', suffix='', decimals=1, length=40, fill='█'):
    percent = ("{0:." + str(decimals) + "f}").format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)
    sys.stdout.write(f'\r{prefix} |{bar}| {percent}% {suffix}')
    sys.stdout.flush()
    if iteration == total:
        print()

# ==========================================
# CORE LOGIC
# ==========================================

def enhance_developer_experience(soup):
    """
    Makes the HTML friendlier for developers by:
    1. Ensuring semantic tags (<nav>, etc) - handled in specific transforms
    2. Adding Viewport Meta tag (critical for Bootstrap responsive behavior)
    3. Adding 'type=button' to generic buttons to prevent form submission issues
    4. formatting tables with Bootstrap classes
    """
    # 1. Viewport Meta
    head = soup.find('head')
    if head:
        meta_viewport = head.find('meta', attrs={'name': 'viewport'})
        if not meta_viewport:
            # Create standard BS5 viewport tag
            new_meta = soup.new_tag('meta', content='width=device-width, initial-scale=1', name='viewport')
            head.insert(0, new_meta)
    
    # 2. Button Safety
    # Buttons without type default to 'submit' in forms, causing bugs.
    buttons = soup.find_all('button')
    for btn in buttons:
        if not btn.get('type'):
            btn['type'] = 'button'

    # 3. Table Styling
    # Webflow tables are often just <table>. Bootstrap needs classes.
    tables = soup.find_all('table')
    for table in tables:
        if 'table' not in table.get('class', []):
            table['class'] = table.get('class', []) + ['table', 'table-hover', 'table-bordered']

def transform_navbar(soup):
    navbars = soup.find_all(class_='w-nav')
    for i, nav in enumerate(navbars):
        # Developer Experience: Convert div to semantic <nav>
        nav.name = 'nav'
        
        container = nav.find(class_='w-container')
        if container:
            container['class'] = [c for c in container['class'] if c != 'w-container'] + ['container']
        
        menu = nav.find(class_='w-nav-menu')
        menu_id = f"navbarContent_{i}"
        
        if menu:
            menu['id'] = menu_id
            
        btn = nav.find(class_='w-nav-button')
        if btn and menu:
            btn['type'] = 'button'
            btn['data-bs-toggle'] = 'collapse'
            btn['data-bs-target'] = f"#{menu_id}"
            btn['aria-controls'] = menu_id
            btn['aria-expanded'] = 'false'
            btn['aria-label'] = 'Toggle navigation'
            
            icon = btn.find(class_='w-icon-nav-menu')
            if icon:
                icon['class'] = ['navbar-toggler-icon']

def transform_dropdowns(soup):
    dropdowns = soup.find_all(class_='w-dropdown')
    for i, dd in enumerate(dropdowns):
        existing_classes = dd.get('class', [])
        if 'dropdown' not in existing_classes:
            dd['class'] = existing_classes + ['dropdown']

        toggle = dd.find(class_='w-dropdown-toggle')
        if toggle:
            toggle_classes = toggle.get('class', [])
            new_classes = [c for c in toggle_classes if c != 'w-dropdown-toggle'] + ['dropdown-toggle']
            toggle['class'] = new_classes
            toggle['type'] = 'button'
            toggle['data-bs-toggle'] = 'dropdown'
            toggle['aria-expanded'] = 'false'
        
        menu = dd.find(class_='w-dropdown-list')
        if menu:
            menu_classes = menu.get('class', [])
            new_menu_classes = [c for c in menu_classes if c != 'w-dropdown-list'] + ['dropdown-menu']
            menu['class'] = new_menu_classes
            
            links = menu.find_all(class_='w-dropdown-link')
            for link in links:
                link_classes = link.get('class', [])
                new_link_classes = [c for c in link_classes if c != 'w-dropdown-link'] + ['dropdown-item']
                link['class'] = new_link_classes

def transform_forms(soup):
    labels = soup.find_all('label')
    for label in labels:
        if 'form-label' not in label.get('class', []):
            label['class'] = label.get('class', []) + ['form-label']

def transform_images(soup):
    images = soup.find_all('img')
    for img in images:
        if 'img-fluid' not in img.get('class', []):
            img['class'] = img.get('class', []) + ['img-fluid']

def transform_slider(soup):
    sliders = soup.find_all(class_='w-slider')
    for i, slider in enumerate(sliders):
        carousel_id = f"carousel_{i}"
        
        slider['id'] = carousel_id
        slider['class'] = [c for c in slider.get('class', []) if c != 'w-slider'] + ['carousel', 'slide']
        slider['data-bs-ride'] = 'carousel'
        
        mask = slider.find(class_='w-slider-mask')
        if mask:
            mask['class'] = [c for c in mask.get('class', []) if c != 'w-slider-mask'] + ['carousel-inner']
            slides = mask.find_all(class_='w-slide')
            for idx, slide in enumerate(slides):
                slide['class'] = [c for c in slide.get('class', []) if c != 'w-slide'] + ['carousel-item']
                if idx == 0:
                    slide['class'].append('active')
        
        left_arrow = slider.find(class_='w-slider-arrow-left')
        right_arrow = slider.find(class_='w-slider-arrow-right')
        
        if left_arrow:
            left_arrow['class'] = 'carousel-control-prev'
            left_arrow['type'] = 'button'
            left_arrow['data-bs-target'] = f"#{carousel_id}"
            left_arrow['data-bs-slide'] = 'prev'
            left_arrow.clear() 
            span = soup.new_tag('span', attrs={'class': 'carousel-control-prev-icon', 'aria-hidden': 'true'})
            left_arrow.append(span)

        if right_arrow:
            right_arrow['class'] = 'carousel-control-next'
            right_arrow['type'] = 'button'
            right_arrow['data-bs-target'] = f"#{carousel_id}"
            right_arrow['data-bs-slide'] = 'next'
            right_arrow.clear()
            span = soup.new_tag('span', attrs={'class': 'carousel-control-next-icon', 'aria-hidden': 'true'})
            right_arrow.append(span)
            
        nav_dots = slider.find(class_='w-slider-nav')
        if nav_dots:
            nav_dots.decompose()

def transform_tabs(soup):
    tabs_wrappers = soup.find_all(class_='w-tabs')
    for i, wrapper in enumerate(tabs_wrappers):
        wrapper_classes = wrapper.get('class', [])
        menu = wrapper.find(class_='w-tab-menu')
        if menu:
            menu.name = 'ul'
            menu['class'] = [c for c in menu.get('class', []) if c != 'w-tab-menu'] + ['nav', 'nav-tabs']
            menu['role'] = 'tablist'
            
            links = menu.find_all(class_='w-tab-link')
            for j, link in enumerate(links):
                tab_target_id = f"tab_{i}_pane_{j}"
                tab_btn_id = f"tab_{i}_btn_{j}"
                
                link.name = 'button'
                link['id'] = tab_btn_id
                link['data-bs-toggle'] = 'tab'
                link['data-bs-target'] = f"#{tab_target_id}"
                link['type'] = 'button'
                link['role'] = 'tab'
                link['aria-controls'] = tab_target_id
                
                old_classes = link.get('class', [])
                new_classes = [c for c in old_classes if c not in ['w-tab-link', 'w--current', 'w-inline-block']] + ['nav-link']
                if 'w--current' in old_classes:
                    new_classes.append('active')
                link['class'] = new_classes
                
                li = soup.new_tag('li', attrs={'class': 'nav-item', 'role': 'presentation'})
                link.wrap(li)

            content = wrapper.find(class_='w-tab-content')
            if content:
                content['class'] = [c for c in content.get('class', []) if c != 'w-tab-content'] + ['tab-content']
                panes = content.find_all(class_='w-tab-pane')
                for j, pane in enumerate(panes):
                    tab_target_id = f"tab_{i}_pane_{j}"
                    tab_btn_id = f"tab_{i}_btn_{j}"
                    
                    pane['id'] = tab_target_id
                    pane['role'] = 'tabpanel'
                    pane['aria-labelledby'] = tab_btn_id
                    
                    old_pane_classes = pane.get('class', [])
                    new_pane_classes = [c for c in old_pane_classes if c not in ['w-tab-pane', 'w--tab-active']] + ['tab-pane', 'fade']
                    
                    if 'w--tab-active' in old_pane_classes:
                        new_pane_classes.extend(['show', 'active'])
                    
                    pane['class'] = new_pane_classes

def transform_pagination(soup):
    """
    Transforms Webflow Pagination (w-pagination-wrapper) to Bootstrap Pagination
    """
    paginations = soup.find_all(class_='w-pagination-wrapper')
    for wrapper in paginations:
        # Create BS structure: nav > ul.pagination
        nav = soup.new_tag('nav', attrs={'aria-label': 'Page navigation'})
        ul = soup.new_tag('ul', attrs={'class': 'pagination'})
        
        # Previous Button
        prev_btn = wrapper.find(class_='w-pagination-previous')
        if prev_btn:
            li = soup.new_tag('li', attrs={'class': 'page-item'})
            # Clean old classes
            prev_btn['class'] = [c for c in prev_btn.get('class', []) if c != 'w-pagination-previous'] + ['page-link']
            # Remove Webflow icon if present and use text or adding generic icon? 
            # Usually Webflow buttons have text. We keep the text content.
            prev_btn.wrap(li)
            ul.append(li)

        # Next Button
        next_btn = wrapper.find(class_='w-pagination-next')
        if next_btn:
            li = soup.new_tag('li', attrs={'class': 'page-item'})
            next_btn['class'] = [c for c in next_btn.get('class', []) if c != 'w-pagination-next'] + ['page-link']
            next_btn.wrap(li)
            ul.append(li)
        
        nav.append(ul)
        wrapper.replace_with(nav)

def transform_cms_structure(soup):
    """
    Cleans up CMS wrapper classes to behave more like standard blocks.
    Does NOT convert to grid automatically (safest approach).
    """
    # w-dyn-list is the main wrapper. 
    # In BS, we might want this to be a generic container or just clean div.
    # We leave it as is, but ensure w-dyn-empty (no items found) is hidden.
    empty_states = soup.find_all(class_='w-dyn-empty')
    for empty in empty_states:
        if 'd-none' not in empty.get('class', []):
            empty['class'] = empty.get('class', []) + ['d-none']

def manage_scripts_and_interactions(soup, warnings):
    body = soup.find('body')
    head = soup.find('head')
    
    scripts = body.find_all('script')
    for script in scripts:
        if 'webflow.js' in script.get('src', ''):
            script.decompose()
            warnings.append("Removed 'webflow.js' (IX2 interactions disabled).")

    if head:
        aos_css_tag = BeautifulSoup(AOS_CSS, 'html.parser')
        head.append(aos_css_tag)
        
    if body:
        aos_js_tag = BeautifulSoup(AOS_JS, 'html.parser')
        body.append(aos_js_tag)
        aos_init_tag = BeautifulSoup(AOS_INIT, 'html.parser')
        body.append(aos_init_tag)

    elements_with_interactions = soup.find_all(attrs={"data-w-id": True})
    for el in elements_with_interactions:
        style = el.get('style', '')
        if 'opacity: 0' in style or 'opacity:0' in style:
            new_style = re.sub(r'opacity:\s*0;?', '', style)
            el['style'] = new_style
            el['data-aos'] = 'fade-up'

def process_html(file_path, output_path):
    warnings = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')

        # 1. Inject Bootstrap CSS
        head = soup.find('head')
        if head:
            bs_link_tag = BeautifulSoup(BOOTSTRAP_CSS, 'html.parser')
            head.append(bs_link_tag)

        # 2. COMPLEX STRUCTURE TRANSFORMS
        enhance_developer_experience(soup) # NEW: DX Enhancements (Tables, Meta, Types)
        transform_navbar(soup)
        transform_dropdowns(soup)
        transform_forms(soup)
        transform_images(soup)
        transform_slider(soup) 
        transform_tabs(soup)
        transform_pagination(soup)    
        transform_cms_structure(soup) 

        # 3. INTERACTION & SCRIPT MANAGEMENT
        manage_scripts_and_interactions(soup, warnings)

        # 4. GENERIC CLASS MAPPING
        for tag in soup.find_all(True):
            if tag.get('class'):
                new_classes = []
                changed = False
                
                for cls in tag['class']:
                    if cls in CLASS_MAP:
                        mapped = CLASS_MAP[cls].split() 
                        new_classes.extend(mapped)
                        changed = True
                    else:
                        new_classes.append(cls)
                
                final_classes = []
                for cls in new_classes:
                    match = re.search(r'w-col-(\d+)', cls)
                    if match:
                        num = match.group(1)
                        final_classes.append(f'col-md-{num}')
                        final_classes.append(f'col-{num}') 
                        changed = True
                    else:
                        final_classes.append(cls)

                if changed:
                    tag['class'] = list(set(final_classes)) 

        # 5. Inject Bootstrap JS
        body = soup.find('body')
        if body:
            bs_script_tag = BeautifulSoup(BOOTSTRAP_JS, 'html.parser')
            body.append(bs_script_tag)

        # 6. Save
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(str(soup.prettify()))
        
        return True, warnings

    except Exception as e:
        return False, [str(e)]

def migrate_site(input_dir, output_dir):
    print(f"🚀 Starting migration from '{input_dir}' to '{output_dir}'...")

    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' not found.")
        return

    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    print("🔍 Scanning files...")
    all_files = []
    for root, dirs, files in os.walk(input_dir):
        for file in files:
            all_files.append(os.path.join(root, file))
    
    total_files = len(all_files)
    processed_count = 0
    report_errors = []
    report_warnings = {}

    print(f"📦 Found {total_files} files. Beginning processing...")
    print_progress_bar(0, total_files, prefix='Progress:', suffix='Starting', length=40)

    for root, dirs, files in os.walk(input_dir):
        rel_path = os.path.relpath(root, input_dir)
        target_root = os.path.join(output_dir, rel_path)
        os.makedirs(target_root, exist_ok=True)

        for file in files:
            src_file = os.path.join(root, file)
            dst_file = os.path.join(target_root, file)
            
            display_name = (file[:20] + '..') if len(file) > 20 else file

            if file.endswith('.html'):
                success, warnings = process_html(src_file, dst_file)
                if not success:
                    report_errors.append(f"{file}: {warnings[0]}")
                elif warnings:
                    report_warnings[file] = warnings
            else:
                try:
                    shutil.copy2(src_file, dst_file)
                except Exception as e:
                    report_errors.append(f"{file} (Copy Failed): {str(e)}")

            processed_count += 1
            print_progress_bar(processed_count, total_files, prefix='Progress:', suffix=f'Processing {display_name}', length=40)

    print("\n" + "="*50)
    print("✨ MIGRATION COMPLETE")
    print("="*50)
    print(f"📂 Output Location: {output_dir}")
    print(f"✅ Files Processed: {processed_count}/{total_files}")
    
    if report_errors:
        print("\n❌ ERRORS FOUND:")
        for err in report_errors:
            print(f"   - {err}")

    if report_warnings:
        print("\n⚠️  WARNINGS & NOTIFICATIONS:")
        for filename, warns in report_warnings.items():
            print(f"   📄 {filename}:")
            for w in set(warns):
                print(f"      - {w}")
    
    print("="*50)

if __name__ == "__main__":
    print("--- Webflow to Bootstrap Migrator ---")
    in_dir = input("Enter path to Webflow export folder (e.g., ./webflow_site): ").strip()
    out_dir = input("Enter output folder name (e.g., ./bootstrap_site): ").strip()
    
    if not in_dir: in_dir = "./webflow_site"
    if not out_dir: out_dir = "./bootstrap_site"

    migrate_site(in_dir, out_dir)