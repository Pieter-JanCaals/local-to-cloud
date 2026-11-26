"""Generator for the local-to-cloud diagrams (one .drawio, one page per step).

Re-run after changes (from the repo root):  python tools/build_talk.py
Writes diagrams/local-to-cloud.drawio.
Every page uses the same small visual system defined at the top.
"""
from xml.sax.saxutils import escape
import itertools, html
from pathlib import Path

# ---------- visual system ----------
FONT = "fontFamily=Segoe UI;"
INK, MUTED = "#1F2937", "#4B5563"
AZ_BLUE, DOCKER_BLUE = "#0078D4", "#2496ED"
RED, RED_BG = "#C50F1F", "#FDE7E9"
NOTE_BG, NOTE_LINE = "#FFF4CE", "#C19C00"

ICON = {
    "docker": "img/lib/mscae/Docker.svg",
    "browser": "img/lib/azure2/general/Browser.svg",
    "globe": "img/lib/azure2/general/Globe.svg",
    "containerapp": "img/lib/azure2/other/Worker_Container_App.svg",
    "caenv": "img/lib/azure2/other/Container_App_Environments.svg",
    "appservice": "img/lib/azure2/app_services/App_Services.svg",
    "plan": "img/lib/azure2/app_services/App_Service_Plans.svg",
    "postgres": "img/lib/azure2/databases/Azure_Database_PostgreSQL_Server.svg",
    "loganalytics": "img/lib/azure2/management_governance/Log_Analytics_Workspaces.svg",
    "appinsights": "img/lib/azure2/devops/Application_Insights.svg",
    "subscription": "img/lib/azure2/general/Subscriptions.svg",
    "rg": "img/lib/azure2/general/Resource_Groups.svg",
    "aks": "img/lib/azure2/compute/Kubernetes_Services.svg",
    "keyvault": "img/lib/azure2/security/Key_Vaults.svg",
    "storage": "img/lib/azure2/storage/Storage_Accounts.svg",
    "functions": "img/lib/azure2/compute/Function_Apps.svg",
    "uami": "img/lib/azure2/identity/Managed_Identities.svg",
    "appreg": "img/lib/azure2/identity/App_Registrations.svg",
    "entra": "img/lib/azure2/identity/Azure_Active_Directory.svg",
    "vnet": "img/lib/azure2/networking/Virtual_Networks.svg",
    "pep": "img/lib/azure2/networking/Private_Endpoint.svg",
    "appgw": "img/lib/azure2/networking/Application_Gateways.svg",
    "firewall": "img/lib/azure2/networking/Firewalls.svg",
    "dns": "img/lib/azure2/networking/DNS_Zones.svg",
    "lb": "img/lib/azure2/networking/Load_Balancers.svg",
    "apim": "img/lib/azure2/integration/API_Management_Services.svg",
}

_ids = itertools.count(1)


class Page:
    def __init__(self, name, w=1400, h=820):
        self.name, self.w, self.h, self.cells = name, w, h, []

    def _add(self, xml, layer=2):
        # z-order: 0 = boundaries (back), 1 = edges, 2 = nodes and text (front, so labels cover lines)
        self.cells.append((layer, len(self.cells), xml))

    def vertex(self, label, x, y, w, h, style, layer=2):
        cid = f"c{next(_ids)}"
        self._add(f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="1">'
                  f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>', layer)
        return cid

    # --- primitives ---
    def title(self, text, sub):
        self.vertex(f"<b>{text}</b>", 40, 24, self.w - 80, 34,
                    f"text;html=1;align=left;verticalAlign=middle;fontSize=24;fontColor={INK};{FONT}")
        self.vertex(sub, 40, 58, self.w - 80, 24,
                    f"text;html=1;align=left;verticalAlign=middle;fontSize=14;fontColor={MUTED};{FONT}")

    def boundary(self, label, x, y, w, h, stroke, fill="none", dashed=True, icon=None, right=False, width=1.5,
                 bottom=False):
        pad = 38 if icon else 12
        st = (f"rounded=1;arcSize=2;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={width};"
              f"{'dashed=1;dashPattern=6 4;' if dashed else ''}verticalAlign={'bottom' if bottom else 'top'};"
              f"{f'align=right;spacingRight={pad};' if right else f'align=left;spacingLeft={pad};'}"
              f"spacingTop=6;spacingBottom=6;fontSize=13;fontStyle=1;fontColor={stroke};{FONT}")
        cid = self.vertex(label, x, y, w, h, st, layer=0)
        if icon:
            self.icon(icon, x + w - 32 if right else x + 10, y + h - 29 if bottom else y + 7, 22, 22)
        return cid

    def icon(self, key, x, y, w=56, h=56, label="", label_w=None, label_bg=None):
        st = (f"image;html=1;aspect=fixed;image={ICON[key]};verticalLabelPosition=bottom;verticalAlign=top;"
              f"labelPosition=center;align=center;fontSize=13;fontColor={INK};spacingTop=2;{FONT}")
        if label_bg:
            st += f"labelBackgroundColor={label_bg};"
        if label_w:
            st += f"labelWidth={label_w};whiteSpace=wrap;"
        return self.vertex(label, x, y, w, h, st)

    def text(self, label, x, y, w, h, size=13, color=INK, align="left", valign="middle"):
        return self.vertex(label, x, y, w, h,
                           f"text;html=1;whiteSpace=wrap;align={align};verticalAlign={valign};fontSize={size};fontColor={color};{FONT}")

    def box(self, label, x, y, w, h, fill="#FFFFFF", stroke="#D1D5DB", size=13, align="left", spacing=12, bold=False):
        return self.vertex(label, x, y, w, h,
                           f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};align={align};"
                           f"verticalAlign=middle;spacingLeft={spacing};spacingRight={spacing};fontSize={size};fontColor={INK};"
                           f"{'fontStyle=1;' if bold else ''}{FONT}")

    def note(self, label, x, y, w, h):
        return self.box(label, x, y, w, h, fill=NOTE_BG, stroke=NOTE_LINE, size=14, spacing=16)

    def warn(self, label, x, y, w, h=26):
        return self.box(label, x, y, w, h, fill=RED_BG, stroke=RED, size=12, align="center", spacing=6)

    def edge(self, src, dst, label="", color=INK, dashed=False, points=(), exit=None, entry=None, width=1.5,
             label_bg="#FFFFFF", lx=0, arrow=True):
        # lx: label position along the edge, -1 (source) .. 1 (target)
        cid = f"e{next(_ids)}"
        st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;jumpStyle=arc;jumpSize=10;"
              f"endArrow={'block' if arrow else 'none'};endFill=1;strokeColor={color};"
              f"strokeWidth={width};fontSize=12;fontColor={color};labelBackgroundColor={label_bg};{FONT}")
        if dashed:
            st += "dashed=1;dashPattern=6 4;"
        if exit:
            st += f"exitX={exit[0]};exitY={exit[1]};exitDx=0;exitDy=0;"
        if entry:
            st += f"entryX={entry[0]};entryY={entry[1]};entryDx=0;entryDy=0;"
        pts = "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in points)
        pts = f'<Array as="points">{pts}</Array>' if pts else ""
        self._add(f'<mxCell id="{cid}" value="{escape(label, {chr(34): "&quot;"})}" style="{st}" edge="1" parent="1" '
                  f'source="{src}" target="{dst}"><mxGeometry x="{lx}" relative="1" as="geometry">{pts}</mxGeometry></mxCell>', 1)
        return cid

    def xml(self):
        body = "".join(c for _, _, c in sorted(self.cells))
        return (f'<diagram id="{self.name[:12].replace(" ", "_")}{next(_ids)}" name="{escape(self.name)}">'
                f'<mxGraphModel dx="1400" dy="820" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
                f'fold="1" page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0" '
                f'background="#FFFFFF"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram>')


def lbl(name, detail):
    return f"<b>{name}</b><br><font style='font-size:11px' color='{MUTED}'>{detail}</font>"



# ---------- side-by-side layout ----------
# Every step after Step 0 shows a compact local panel (left) next to the cloud panel (right).
# The cloud side gets most of the width; later steps (networking) need the room.
PAGE_W, PAGE_H = 1940, 1060
LEFT_X, RIGHT_X, PANEL_Y = 40, 540, 150
HEADER_Y = 92          # "Local" / "Cloud" headers
LOCAL_BAND = "#F1F3F5"  # grey background behind the whole local side
LOCAL_W, CLOUD_W = 440, 1160
COMPOSE_BG, AKS_BG = "#EEF6FD", "#EEF6FD"
SUB_COLOR, RG_COLOR = "#B07A00", "#6B7280"
ENTRA_COLOR = "#4F52B2"
ENTRA_ROW_Y, ENTRA_ROW_H = PANEL_Y + 760, 95   # page y of the Entra ID tenant row on the identity page

ID_BACKEND, ID_BACKEND_BG = "#7A3DB8", "#F3ECFA"      # colour of id-app-backend and its role assignments
ID_FUNCS, ID_FUNCS_BG = "#B45309", "#FEF3E2"          # colour of id-app-functions and its role assignments
ID_FRONTEND = "#0F766E"                               # colour of the frontend's app registration


def side_page(name, title, sub, h=PAGE_H):
    p = Page(name, w=PAGE_W, h=h)
    p.title(title, sub)
    return p


def ghost(p, x, y, name, w=195, h=48):
    """Grey dashed box: something the app doesn't have locally but needs in the cloud."""
    return p.vertex(f"<b>{name}</b>", x, y, w, h,
                    f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9CA3AF;"
                    f"strokeWidth=1.5;dashed=1;dashPattern=5 4;align=center;verticalAlign=middle;fontSize=14;"
                    f"fontColor={INK};{FONT}")


def local_panel(p, ox=LEFT_X, oy=PANEL_Y - 34, cloud_needs=True, secrets=False, auth=False, url=None):
    """Developer laptop: frontend, backend and database in docker compose on localhost.
    cloud_needs: a 'Needed in the cloud' group with grey dashed boxes for what the laptop doesn't have.
    secrets: appsettings.json with the plain-text connection string, under the backend.
    auth: one grey dashed 'Authentication' box, on the same row as the cloud's Entra ID tenant (app registrations)."""
    compose_h = 290 if secrets else 200
    needs = ["Automation", "Credential store", "Logging", "Load balancing"]
    rows = (len(needs) + 1) // 2
    needs_y = oy + 64 + compose_h + 30
    laptop_h = (needs_y - oy - 24) + (40 + rows * 60 if cloud_needs else 0)
    if not cloud_needs:
        laptop_h = compose_h + 60

    # grey band behind the local side + header: a clear split from the cloud side
    p.vertex("", 20, HEADER_Y - 8, LOCAL_W + 40, p.h - HEADER_Y - 12,
             f"rounded=1;arcSize=2;html=1;fillColor={LOCAL_BAND};strokeColor=none;", layer=0)
    p.text("<b>Local</b>", ox, HEADER_Y, 300, 30, size=20, color=INK)
    p.boundary("Developer laptop", ox, oy + 24, LOCAL_W, laptop_h, stroke="#6B7280")
    p.boundary("docker compose · localhost", ox + 95, oy + 64, 330, compose_h, stroke=DOCKER_BLUE,
               fill=COMPOSE_BG, icon="docker")

    def node(cx, name, detail):
        return p.icon("docker", ox + cx - 28, oy + 140, 56, 56, lbl(name, detail), label_w=106,
                      label_bg=COMPOSE_BG)

    p.icon("browser", ox + (18 if url else 22), oy + 140, 56, 56, url_label(url) if url else "<b>Browser</b>",
           label_w=92)
    node(150, "Frontend", "port 3000")
    node(260, "Backend API", ".NET · port 8080")
    node(370, "PostgreSQL", "port 5432")

    if secrets:
        p.box(f"<b>appsettings.json</b><br><font face='Consolas' style='font-size:12px'>"
              f"Host=localhost;Database=app;<br>Username=app;"
              f"<font color='{RED}'><b>Password=Sup3rS3cret!</b></font></font>",
              ox + 112, oy + 262, 296, 80, fill="#FFFFFF", stroke=RED, size=13)

    if cloud_needs:
        p.text("<b>Needed in the cloud</b>", ox + 20, needs_y, 300, 24, size=14, color=MUTED)
        for i, name in enumerate(needs):
            ghost(p, ox + 20 + (i % 2) * 210, needs_y + 34 + (i // 2) * 60, name)
    if auth:
        p.vertex(lbl("Authentication", "needed in the cloud"), ox, ENTRA_ROW_Y, LOCAL_W, ENTRA_ROW_H,
                 f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#9CA3AF;"
                 f"strokeWidth=1.5;dashed=1;dashPattern=5 4;align=center;verticalAlign=middle;fontSize=15;"
                 f"fontColor={INK};{FONT}")


def cloud_platform_panel(p, ox=RIGHT_X, oy=PANEL_Y, identity=False):
    """Enterprise subscription layout without the network (same subscriptions and positions as the networking page):
    platform team: sub-integration (shared APIM), sub-aks-platform (shared AKS), sub-management (Log Analytics);
    app team: sub-app landing zone with the app's own resource groups.
    identity: workloads in cards with their identity, role chips on the resources, Entra ID tenant row."""
    def X(x):
        return ox + x

    def Y(y):
        return oy + y

    def ic(key, cx, y, size, label="", w=140, bg=None):
        return p.icon(key, X(cx - size / 2), Y(y), size, size, label, label_w=w, label_bg=bg)

    rg_h = 240 if identity else 170
    app_bottom = 478 + rg_h + 20
    azure_h = (ENTRA_ROW_Y - oy + ENTRA_ROW_H + 30) if identity else app_bottom + 30

    p.text("<b>Cloud</b>", ox, HEADER_Y, 300, 30, size=20, color=INK)
    p.boundary("Azure", X(100), Y(-10), 1260, azure_h, stroke=AZ_BLUE, dashed=False, width=3, right=True)
    p.text("Internet", X(-2), Y(122), 80, 20, size=12, color=MUTED, align="center")
    ic("browser", 38, 150, 56, "<b>Browser</b>", w=80)

    # ---- platform team: shared API Management, shared AKS, management ----
    p.text("<b>Platform team</b>", X(125), Y(10), 300, 24, size=14, color=MUTED)

    # without the hub (that arrives with networking) the three platform subscriptions share the row
    p.boundary("sub-integration", X(125), Y(40), 390, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    ic("apim", 320, 130, 48, lbl("API Management", "shared"))

    p.boundary("sub-aks-platform", X(535), Y(40), 400, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    p.boundary("AKS cluster (shared)", X(550), Y(78), 370, 315, stroke=AZ_BLUE, fill=AKS_BG, dashed=False, icon="aks")
    p.boundary("namespace app", X(565), Y(112), 340, 268, stroke=AZ_BLUE, fill="#FFFFFF")
    ic("aks", 650, 240, 48, lbl("Frontend", "Deployment"), w=130, bg="#FFFFFF")
    ic("aks", 817, 240, 48, lbl("Backend API", ".NET · Deployment"), w=130, bg="#FFFFFF")

    p.boundary("sub-management", X(955), Y(40), 380, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    ic("loganalytics", 1145, 110, 48, lbl("Log Analytics", "workspace"), w=130)

    # ---- app team: the app's landing zone ----
    p.text("<b>App team</b>", X(125), Y(413), 300, 24, size=14, color=MUTED)
    p.boundary("sub-app · landing zone", X(125), Y(440), 1210, app_bottom - 440, stroke=SUB_COLOR, dashed=False,
               icon="subscription")
    for label, x, w in (("rg-app-data", 175, 385), ("rg-app-security", 575, 170), ("rg-app-monitoring", 760, 180),
                        ("rg-app-compute", 955, 345)):
        p.boundary(label, X(x), Y(478), w, rg_h, stroke=RG_COLOR, icon="rg", bottom=True)
    ic("postgres", 300, 500, 48, lbl("PostgreSQL", "Flexible Server"), w=130)
    ic("storage", 475, 500, 48, "<b>Storage Account</b>", w=130)
    ic("keyvault", 660, 500, 48, "<b>Key Vault</b>", w=130)
    ic("appinsights", 850, 500, 48, "<b>Application Insights</b>", w=150)
    ic("functions", 1127, 545 if identity else 500, 48, lbl("Function App", ".NET"), w=130)

    if identity:
        # card around each workload; the header is the identity it runs as / signs users in with
        def card(x, y, w, h, color, header):
            p.vertex("", X(x), Y(y), w, h,
                     f"rounded=1;arcSize=6;html=1;fillColor=#FFFFFF;strokeColor={color};strokeWidth=2;", layer=0)
            for i, (icon, kind, name) in enumerate(header):
                hy = y + 8 + i * 36
                p.icon(icon, X(x + 10), Y(hy + 2), 26, 26)
                p.text(f"<font style='font-size:10px' color='{MUTED}'>{kind}</font><br><b>{name}</b>",
                       X(x + 42), Y(hy - 2), w - 48, 34, size=13, color=color)

        card(575, 150, 150, 222, ID_FRONTEND, [("appreg", "App registration", "app-frontend")])
        card(740, 150, 155, 222, ID_BACKEND, [("uami", "Managed identity", "id-app-backend"),
                                              ("appreg", "App registration", "app-backend")])
        card(1040, 492, 175, 145, ID_FUNCS, [("uami", "Managed identity", "id-app-functions")])

        # role assignments, shown on the resource they are scoped to
        def chip(cx, y, text, color, bg, w=165):
            p.vertex(text, X(cx - w / 2), Y(y), w, 24,
                     f"rounded=1;arcSize=40;whiteSpace=wrap;html=1;fillColor={bg};strokeColor={color};"
                     f"align=center;verticalAlign=middle;fontSize=11;fontStyle=1;fontColor={color};{FONT}")

        chip(300, 592, "Entra ID · database role", ID_BACKEND, ID_BACKEND_BG)
        chip(300, 622, "Entra ID · database role", ID_FUNCS, ID_FUNCS_BG)
        chip(475, 580, "Storage Blob Data Owner", ID_FUNCS, ID_FUNCS_BG)
        chip(660, 580, "Key Vault Secrets User", ID_BACKEND, ID_BACKEND_BG)
        chip(850, 580, "Monitoring Metrics Publisher", ID_BACKEND, ID_BACKEND_BG, w=172)
        chip(850, 610, "Monitoring Metrics Publisher", ID_FUNCS, ID_FUNCS_BG, w=172)

        # app registrations live in the Entra ID tenant, outside the subscriptions
        p.boundary("Microsoft Entra ID tenant", X(125), ENTRA_ROW_Y, 1210, ENTRA_ROW_H, stroke=ENTRA_COLOR,
                   dashed=False, icon="entra")
        for x, name, detail, color in ((200, "app-frontend", "App registration · user sign-in", ID_FRONTEND),
                                       (560, "app-backend", "App registration · exposes the API: scope, app roles",
                                        ID_BACKEND)):
            p.icon("appreg", X(x), ENTRA_ROW_Y + 35, 44, 44)
            p.text(f"<b>{name}</b><br><font style='font-size:11px' color='{MUTED}'>{detail}</font>",
                   X(x + 54), ENTRA_ROW_Y + 35, 300, 44, size=13, color=color)


# ---------- page 1: local ----------
def page_local():
    p = side_page("1 · Local (docker compose)", "Step 0 · Local",
                  "Frontend, backend API and PostgreSQL, run with docker compose")
    local_panel(p, cloud_needs=False)
    return p


# ---------- page 2: resource selection ----------
def page_resources():
    p = side_page("2 · Resource selection", "Step 1 · Resource selection",
                  "The same app in an enterprise Azure, plus automation, a credential store, logging and load balancing: "
                  "shared platform subscriptions and the app's own landing zone")
    local_panel(p)
    cloud_platform_panel(p)
    return p


# ---------- page 3: identity ----------
def page_identity():
    p = side_page("3 · Identity", "Step 2 · Identity",
                  "Passwords and connection strings replaced by user-assigned managed identities and RBAC; "
                  "user sign-in through an app registration")
    local_panel(p, cloud_needs=False, secrets=True, auth=True)
    cloud_platform_panel(p, identity=True)
    return p


NET_COLOR = "#2F7D32"   # VNets and subnets
NET_PAGE_W, NET_PAGE_H = PAGE_W, PAGE_H
APP_URL = "myfancyapp.elmos.be"


def url_label(url):
    return f"<b>Browser</b><br><font face='Consolas' style='font-size:11px' color='{AZ_BLUE}'>{url}</font>"


def cloud_network_panel(p, ox=RIGHT_X, oy=PANEL_Y):
    """Enterprise networking: platform subscriptions (hub, shared APIM, shared AKS, management) and the app's
    landing zone. Each subscription has its own VNet; spokes are peered to the platform team's hub.
    The browser reaches the app through the hub: Application Gateway (WAF) sends / to the frontend and
    /api through API Management to the backend, both via the cluster's ingress controller."""
    def X(x):
        return ox + x

    def Y(y):
        return oy + y

    def ic(key, cx, y, size, label="", w=140, bg=None):
        return p.icon(key, X(cx - size / 2), Y(y), size, size, label, label_w=w, label_bg=bg)

    def vnet(label, x, y, w, h):
        return p.boundary(label, X(x), Y(y), w, h, stroke=NET_COLOR, dashed=False, icon="vnet")

    def subnet(label, x, y, w, h):
        return p.boundary(label, X(x), Y(y), w, h, stroke=NET_COLOR)

    def flow(src, dst, label="", **kw):
        return p.edge(src, dst, label, color=AZ_BLUE, width=2, **kw)

    def peering(src, dst, **kw):
        return p.edge(src, dst, "peering", color=NET_COLOR, width=3, arrow=False, **kw)

    p.text("<b>Cloud</b>", ox, HEADER_Y, 300, 30, size=20, color=INK)
    p.boundary("Azure", X(100), Y(-10), 1260, 895, stroke=AZ_BLUE, dashed=False, width=3, right=True)
    p.text("Internet", X(-2), Y(122), 80, 20, size=12, color=MUTED, align="center")
    browser = ic("browser", 38, 150, 56, url_label(APP_URL), w=150)

    # ---- platform team: hub, shared API Management, shared AKS, management ----
    p.text("<b>Platform team</b>", X(125), Y(10), 300, 24, size=14, color=MUTED)

    p.boundary("sub-connectivity", X(125), Y(40), 380, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    hub = vnet("vnet-hub", 140, 78, 350, 232)
    subnet("snet-appgw", 152, 112, 150, 186)
    subnet("AzureFirewallSubnet", 312, 112, 168, 186)
    appgw = ic("appgw", 227, 154, 48, lbl("Application Gateway", "WAF · public IP"))
    ic("firewall", 396, 215, 48, "<b>Azure Firewall</b>")
    ic("dns", 230, 322, 40, lbl("Public DNS zone", "elmos.be"))
    ic("dns", 400, 322, 40, lbl("Private DNS zones", "privatelink.*"))

    p.boundary("sub-integration", X(525), Y(40), 220, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    apim_vnet = vnet("vnet-apim", 540, 78, 190, 315)
    subnet("snet-apim", 552, 112, 166, 268)
    apim = ic("apim", 635, 250, 48, lbl("API Management", "internal · shared"))

    p.boundary("sub-aks-platform", X(765), Y(40), 380, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    aks_vnet = vnet("vnet-aks", 780, 78, 350, 315)
    p.boundary("AKS cluster (shared)", X(795), Y(110), 320, 270, stroke=AZ_BLUE, fill=AKS_BG, dashed=False,
               icon="aks")
    ingress = ic("lb", 852, 156, 44, lbl("Ingress controller", "internal load balancer"), w=110, bg=AKS_BG)
    p.boundary("namespace app", X(915), Y(140), 185, 230, stroke=AZ_BLUE, fill="#FFFFFF")
    fe = ic("aks", 1007, 178, 44, lbl("Frontend", "Deployment"), w=130, bg="#FFFFFF")
    be = ic("aks", 1007, 280, 44, lbl("Backend API", ".NET · Deployment"), w=130, bg="#FFFFFF")

    p.boundary("sub-management", X(1165), Y(40), 170, 365, stroke=SUB_COLOR, dashed=False, icon="subscription")
    ic("loganalytics", 1250, 110, 48, lbl("Log Analytics", "workspace"), w=130)

    # ---- app team: the app's landing zone ----
    p.text("<b>App team</b>", X(125), Y(413), 300, 24, size=14, color=MUTED)
    p.boundary("sub-app · landing zone", X(125), Y(440), 1210, 430, stroke=SUB_COLOR, dashed=False,
               icon="subscription")
    p.boundary("rg-app-network", X(145), Y(478), 1170, 190, stroke=RG_COLOR, icon="rg")
    app_vnet = vnet("vnet-app", 160, 512, 1140, 146)
    subnet("snet-pep · private endpoints", 175, 546, 605, 100)
    snet_func = subnet("snet-func · VNet integration", 955, 546, 330, 100)

    # resource group labels at the bottom, so the private endpoint links don't run through them
    for label, x, w in (("rg-app-data", 175, 385), ("rg-app-security", 575, 170), ("rg-app-monitoring", 760, 180),
                        ("rg-app-compute", 955, 345)):
        p.boundary(label, X(x), Y(690), w, 170, stroke=RG_COLOR, icon="rg", bottom=True)
    psql = ic("postgres", 300, 712, 48, lbl("PostgreSQL", "Flexible Server"), w=130)
    st = ic("storage", 480, 712, 48, "<b>Storage Account</b>", w=130)
    kv = ic("keyvault", 660, 712, 48, "<b>Key Vault</b>", w=130)
    ic("appinsights", 850, 712, 48, "<b>Application Insights</b>", w=150)
    fn = ic("functions", 1127, 712, 48, lbl("Function App", ".NET"), w=130)

    # private endpoint for each PaaS resource, directly above it
    for cx, target in ((300, psql), (480, st), (660, kv)):
        pep = ic("pep", cx, 578, 36)
        p.edge(pep, target, color=NET_COLOR, dashed=True, arrow=False, exit=(0.5, 1), entry=(0.5, 0))
    p.edge(fn, snet_func, color=NET_COLOR, dashed=True, arrow=False, exit=(0.5, 0), entry=((1127 - 955) / 330, 1))

    # peering: every spoke VNet to the hub
    peering(hub, apim_vnet, exit=(1, (288 - 78) / 232), entry=(0, (288 - 78) / 315))
    peering(hub, aks_vnet, exit=(1, (304 - 78) / 232), entry=(0.5, 1),
            points=[(X(508), Y(304)), (X(508), Y(424)), (X(955), Y(424))])
    peering(hub, app_vnet, exit=(0.5, 1), entry=((315 - 160) / 1140, 0))

    # how the browser reaches the app: / to the frontend, /api through API Management to the backend
    flow(browser, appgw, exit=(1, 0.5), entry=(0, 0.5))
    flow(appgw, ingress, "/", exit=(1, 0.3), entry=(0, 0.3), lx=-0.55)
    flow(appgw, apim, "/api", exit=(1, 0.8), entry=(0, 0.5), points=[(X(515), Y(192)), (X(515), Y(274))], lx=-0.45)
    flow(apim, ingress, exit=(1, 0.5), entry=(0, 0.8), points=[(X(790), Y(274)), (X(790), Y(191))])
    flow(ingress, fe, exit=(1, 0.3), entry=(0, 0.5), points=[(X(935), Y(169)), (X(935), Y(200))])
    flow(ingress, be, exit=(1, 0.8), entry=(0, 0.5), points=[(X(900), Y(191)), (X(900), Y(302))])


# ---------- page 4: networking ----------
def page_networking():
    p = Page("4 · Networking", w=NET_PAGE_W, h=NET_PAGE_H)
    p.title("Step 3 · Networking",
            "Every subscription has its own VNet, peered to the platform team's hub; "
            "the browser reaches the app through the hub")
    local_panel(p, cloud_needs=False, url="localhost:3000")
    cloud_network_panel(p)
    return p


def build(path=Path(__file__).resolve().parent.parent / "diagrams" / "local-to-cloud.drawio"):
    pages = [page_local(), page_resources(), page_identity(), page_networking()]
    xml = '<mxfile host="Electron" type="device">' + "".join(pg.xml() for pg in pages) + "</mxfile>"
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)
    return path, len(pages)


if __name__ == "__main__":
    print(build())
