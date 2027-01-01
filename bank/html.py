from bank import item, short


def page(code, level, marks, source, topic, title, prompt, tab, body, head="", figure=False):
    solution = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{tab}</title>
  {head}
</head>
<body>
{body}
</body>
</html>""".replace("  \n</head>", "</head>")
    prompt += f'\nSubmit a complete HTML5 document in English (lang="en", UTF-8). Set the browser title to "{tab}".'
    return item(code, level, marks, source, topic, title, prompt, solution, kind="html",
                figure=body if figure else "", tab=tab)


HTML = [
    short("H1", 1, 2, "L13 pp.5–6 · 22/23 Q1a", "HTTP · request and response",
          "A missing timetable",
          "A browser requests /timetable and then a missing icon. Name the stateless application protocol used on the Web. Give the status codes for a successful retrieval and a missing file, in that order.",
          "HTTP. The server returns 200 for the timetable and 404 for the missing icon.",
          ("Protocol", r"\bhttp\b|hypertext transfer protocol"), ("Status codes in request order", r"\b200\b.*\b404\b")),
    short("H2", 1, 2, "L13 pp.9–14 · 23/24 Q1b", "Elements · attributes",
          "A link with no destination",
          'In <a>Prospectus</a>, what is an HTML attribute and where does it go? Give the corrected element for a link to guide.pdf.',
          'An attribute supplies extra information in the opening tag. <a href="guide.pdf">Prospectus</a>',
          ("Purpose and placement", "information|detail|propert|specif|setting|value|data", "opening|start tag"),
          ("Working link", r"""<a\s+href\s*=\s*['"]?guide\.pdf['"]?\s*>Prospectus</a>""")),
    page("H3", 1, 4, "L13 pp.11–16 · 22/23 Q1c", "Headings · paragraph · line break · ordered list",
         "The listening test",
         "Reproduce the figure using a level-one heading, one paragraph containing a line break and a numbered list. Do not type the numbers yourself. No CSS is needed.",
         "Language Centre", """<h1>Listening test</h1>
<p>Room 204<br>Doors open at 9</p>
<ol><li>Collect headphones</li><li>Check the volume</li><li>Wait for the signal</li></ol>""", figure=True),
    page("H4", 2, 5, "L13 pp.17–20, 29 · 24/25 A3", "Clickable image · relative paths · alternative text",
         "Visit the archive",
         'An archive wants a single image that opens https://archive.example.org/ when clicked. The file gate.jpg is in the images subdirectory. Display it at 240 by 160 pixels and supply the accessible name "Visit the archive". Do not add a separate text link.',
         "City Archive", """<a href="https://archive.example.org/">
  <img src="images/gate.jpg" alt="Visit the archive" width="240" height="160">
</a>"""),
    page("H5", 2, 5, "L13 pp.13–16 · 23/24 Q1c", "Nesting · unordered and ordered lists",
         "The festival programme",
         "Write the HTML needed to reproduce the figure. The heading is level one. The programme is a bulleted list with a fresh numbered list inside each item. No CSS is needed.",
         "Film Society | Weekend", """<h1>Screenings</h1>
<ul>
  <li>Friday<ol><li>Low Tide</li><li>Night Bus</li></ol></li>
  <li>Saturday<ol><li>Six Bells</li><li>Voyage</li></ol></li>
  <li>Sunday<ol><li>Home</li></ol></li>
</ul>""", figure=True),
    short("H6", 2, 3, "L13 pp.34–36, 43–44 · 22/23 Q1b, 24/25 A2", "HTML · CSS · DOM · rendering",
          "One document, two appearances",
          "A browser displays a heading before a slow stylesheet arrives. Explain what HTML and CSS each contribute. What is the DOM and how is it used to display the page? Give a CSS rule that makes all h1 text navy.",
          "HTML describes content and structure. The browser parses it into a DOM tree of nodes. CSS controls presentation. The browser applies styles to the nodes, computes layout and paints the page. h1 { color: navy; }",
          ("HTML's role", "html", "structur|semantic|content"), ("CSS's role and example", "css", r"h1\s*\{\s*color\s*:\s*navy"),
          ("DOM and rendering", "tree|hierarch", "style|css", "render|layout|paint|draw|display")),
    page("H7", 2, 5, "L13 pp.24–26, 29 · 24/25 A4", "Forms · POST · labels · submitted names",
         "Reserve a seat",
         'Create the form used by the /reserve handler. Submit by POST. In order, include a text input (id="who", name="reader", initial value "Guest") and a number input (id="qty", name="seats"). Precede each with a label linked by for, reading "Name" and "Seats" respectively. Finish with a submit input labelled "Reserve".',
         "Reading Room", """<form action="/reserve" method="post">
  <label for="who">Name</label><input type="text" id="who" name="reader" value="Guest">
  <label for="qty">Seats</label><input type="number" id="qty" name="seats">
  <input type="submit" value="Reserve">
</form>"""),
    page("H8", 2, 5, "L13 pp.17, 24–26", "GET vs POST · password · mailto",
         "Search and staff access",
         'Write two separate forms. First, retrieve /find by GET with a text field named q. Then POST to /access with a masked field named pin. Use the field names as IDs, with preceding linked labels "Title" and "PIN". End each form with a submit input labelled "Find" or "Enter", respectively. Follow them with an "Email us" link to help@example.org.',
         "Library", """<form action="/find" method="get">
  <label for="q">Title</label><input type="text" id="q" name="q">
  <input type="submit" value="Find">
</form>
<form action="/access" method="post">
  <label for="pin">PIN</label><input type="password" id="pin" name="pin">
  <input type="submit" value="Enter">
</form>
<a href="mailto:help@example.org">Email us</a>"""),
    short("H9", 2, 3, "L17 pp.4–23 · 24/25 A1", "JavaScript · events · DOM · validation · AJAX",
          "Why did the form stay open?",
          "The handler below runs when the form is submitted. Identify the language and where it runs. What happens for a blank value? Explain why the server still checks the input. Name the technique for fetching availability without reloading the page. No script is required.",
          "JavaScript runs in the browser. The submit event changes the message to Required and prevents submission if blank. Client checks can be disabled or bypassed, so the server must validate too. AJAX can update availability without a reload.",
          ("Language and location", "javascript", "browser|client"), ("Blank case", "required", "prevent|cancel|stop|block|no request|not submit|won't submit"),
          ("Trust boundary and partial update", "bypass|disabl|untrusted|tamper|skip|direct", "ajax|asynchronous|fetch"),
          schema="""<form onsubmit="return check()"> ... </form>
function check() {
  if (document.getElementById('seat').value === '') {
    document.getElementById('msg').textContent = 'Required';
    return false;
  }
  return true;
}"""),
    page("H10", 3, 6, "L13 pp.21–22", "Table sections · caption · merged cells",
         "A room shared by two sessions",
         'Reproduce the timetable using one table with border="1". Use a caption, a header row of column headings, a body of data cells and a footer. Merge the room vertically and the final notice horizontally. Make the notice bold.',
         "Workshop rota", """<table border="1">
  <caption>Workshop rota</caption>
  <thead><tr><th>Room</th><th>Time</th><th>Topic</th></tr></thead>
  <tbody>
    <tr><td rowspan="2">B12</td><td>10</td><td>Sound</td></tr>
    <tr><td>11</td><td>Light</td></tr>
  </tbody>
  <tfoot><tr><td colspan="3"><b>Closed at noon</b></td></tr></tfoot>
</table>""", figure=True),
    page("H11", 3, 6, "L13 pp.23, 36–42", "div · span · selectors · internal CSS · units",
         "An overdue notice",
         'Inside a div with ID slip place one paragraph reading "Due today", with just "today" in a span of class urgent. Use an internal stylesheet in the head. Use an element selector to centre paragraphs, a class selector to make urgent text #ff0000, and an ID selector to give the slip width 80%, padding 10px, a 1px solid black border and margin 1cm.',
         "Loan", '<div id="slip"><p>Due <span class="urgent">today</span></p></div>',
         """<style>
    p { text-align: center; }
    .urgent { color: #ff0000; }
    #slip { width: 80%; padding: 10px; border: 1px solid black; margin: 1cm; }
  </style>"""),
    short("H12", 3, 4, "L13 pp.39–42", "Cascade · specificity · source order · inline CSS · box model",
          "Which rule wins?",
          "Give the text colour and the horizontal space occupied including both margins, in pixels (content-box). Explain the two tie-breaking rules involved. What colour would an inline style of color: purple give? Assume normal author rules.",
          "Blue wins by ID specificity. With equal specificity the later rule wins. Width is 120 + 2 × (8 + 2 + 5) = 150px. Inline gives purple.",
          ("Winning colour and priority", "blue", "specific|priority|stronger|higher"),
          ("Equal priority", "later|last|order|latter"), ("Width and inline colour", r"\b150", "purple"),
          schema="""<p id="note" class="msg">Open</p>
#note { color: rgb(255, 0, 0); }
#note { color: blue; }
.msg { color: green; }
p { width:120px; margin:5px; border:2px solid; padding:8px; }"""),
    page("H13", 3, 6, "L13 pp.15–18, 27, 40", "Semantic regions · external CSS · links · entities",
         "Campus news",
         'Link news.css as an external stylesheet. Mark up these five regions in order using the appropriate semantic elements. Use only the stated headings, link and paragraphs.\nA page header with level-one heading "News". Navigation with the link "Home" to index.html.\nA section headed "Today" at level two containing an article with level-three heading "Regatta" and paragraph "Noon".\nA complementary aside with paragraph "Forecast" and a footer with paragraph "© Rowing Club".',
         "Club news", """<header><h1>News</h1></header>
<nav><a href="index.html">Home</a></nav>
<section><h2>Today</h2><article><h3>Regatta</h3><p>Noon</p></article></section>
<aside><p>Forecast</p></aside>
<footer><p>&copy; Rowing Club</p></footer>""", '<link rel="stylesheet" href="news.css">'),
    short("H14", 2, 3, "L13 pp.27–32, 44–45", "Accessibility · keyboard · contrast · inspection",
          "The booking page audit",
          "A booking page has pale grey text on white, a clickable div that only responds to a mouse, and an input with no accessible name. Suggest one concrete fix for each problem. Name one accessibility audit tool and the browser panel for inspecting the live DOM.",
          "Increase colour contrast. Use a native button for keyboard access. Associate a label with the input using for and id. Audit with WAVE or Lighthouse and inspect the Elements panel.",
          ("Readability and input device", "contrast|dark|black", "keyboard|button|tabindex|focus"),
          ("Accessible name", "label"), ("Audit and inspection", "wave|lighthouse|axe", "elements|inspector")),
    short("H15", 1, 3, "L13 pp.5–6, 26, 32 · 22/23 Q1a", "Server errors · statelessness · validation tools",
          "The portal is down",
          "Give the HTTP codes for an unexpected server error and temporary service unavailability in that order. What does stateless mean for successive HTTP requests? Name a service for checking the validity of the returned HTML.",
          "500 and 503. HTTP keeps no memory of earlier requests, so each request stands on its own. Use the W3C Markup Validation Service.",
          ("Two server responses", r"\b500\b.*\b503\b"), ("Stateless protocol", "independent|no memory|does not remember|doesn't remember|no state|no record|not retain|own"),
          ("Markup validation", "w3c|validator.w3.org|validator.nu"),
          note="The CSS counterpart checks stylesheet syntax. Browser developer tools inspect the live DOM. HTTP 418 is the teapot joke mentioned on the slide."),
]
