#@ File (label="Folder with .ims images (one sub-folder per mouse, named by mouse ID)", style="directory") inDir
#@ File (label="Folder to save results", style="directory") outDir
#@ String (label="Start", choices={"Continue where I stopped", "Go to a specific image", "Review one channel for all measured images", "Edit mouse details (genotype, drug, mounting medium)", "Start from the beginning"}, style="radioButtonVertical") startMode
#@ String (visibility=MESSAGE, value="<html><b>CHANNELS TO ANALYSE</b> - untick what you do not want this time</html>", required=false) chanHeader
#@ Boolean (label="CD68 - whole field (% area, intensity)", value=true) doCD68
#@ String (label="Iba1 - cell count", choices={"Suggest cells automatically - I check and edit", "Count all cells myself", "Do not count Iba1"}, style="radioButtonVertical") iba1Mode
#@ Boolean (label="Iba1 - intensity, whole field (% area, mean, intden above threshold)", value=true) doIba1Int
#@ Boolean (label="GFAP - boxes", value=true) doGFAP
#@ Integer (label="Rolling ball radius (pixels)", value=50) rollingRadius
#@ Integer (label="CD68 threshold (lower)", value=20) thrCD68
#@ Integer (label="GFAP threshold (lower)", value=30) thrGFAP
#@ Integer (label="Iba1 threshold (lower) - for intden and % area", value=40) thrIba1
#@ Integer (label="GFAP box width (pixels)", value=100) boxW_px
#@ Integer (label="GFAP box height (pixels)", value=200) boxH_px
#@ String (label="Region 1 name", value="DG") region1Name
#@ String (label="Region 2 name", value="CA") region2Name
#@ Integer (label="Boxes per region", value=2, min=1, max=5) boxesPerRegion
#@ Boolean (label="Pause after each image to review", value=true) review
#@ Boolean (label="CD68 artifact check as its own step (original image, auto contrast)", value=true) showRawCD68
#@ Boolean (label="Change display settings (brightness, display ranges, box angle, files to skip)", value=false) advSettings

# Iba1 / GFAP / CD68 analysis for Imaris (.ims) confocal images, for Fiji.
#
# HOW TO RUN: Fiji > File > Open... (this .py file) > Run.
# Put the images in one sub-folder per mouse, named with the mouse ID
# (e.g. 3178/, A0832/). Genotype and drug are asked once per mouse and kept
# in "mouse list - ID genotype drug mounting medium.csv" in the results folder (you can also fill that file in
# beforehand: columns ID,GEN,DRUG).
#
# FOR EACH IMAGE:
#   1. Channels are found by NAME (Confocal - Red = CD68, Far Red = Iba1,
#      Green = GFAP, Blue = DAPI), so the changing C= number does not matter.
#   2. CD68: Subtract Background (rolling ball 50, default options) on the whole
#      Red channel, threshold [thrCD68-65535], measure whole field
#      (Limit to threshold).
#   2b. CD68 CHECK (own step): original CD68 image with auto contrast; click a
#      button to see the yellow outlines of what was counted. Choose: keep /
#      exclude CD68 only (Iba1 + GFAP still used) / exclude the whole image
#      (Iba1 and GFAP are then skipped for it).
#   3. Iba1 (count + check in one window; same 3 choices: keep / exclude Iba1
#      only / exclude whole image): either the script SUGGESTS cells automatically and you add missed
#      ones / remove wrong ones (or clear them all and count yourself), or you
#      count every cell by hand - chosen in the settings. The final count is
#      always the one you checked. Points are saved and re-loaded for editing
#      if you run the image again. How many suggestions you kept, added and
#      removed is recorded.
#   4. GFAP check first (keep / exclude GFAP only / exclude whole image), then
#      GFAP (regions reported separately, never pooled): place the fixed-size boxes one by one (default 2 x "DG", 2 x "CA",
#      100 x 200 pixels), OK after each. Each box can be moved AND rotated
#      (drag an end handle); its size is always reset to the fixed size.
#      The image itself is never rotated (rotating would change pixel values). Subtract Background on the whole Green
#      channel, threshold [thrGFAP-65535], measure inside each box.
#   DISPLAY: every window (Iba1 counting, GFAP boxes, CD68 and GFAP results)
#      is a multi-channel image: change the contrast of any channel with
#      Image > Adjust > Brightness/Contrast, hide channels with the Channels
#      Tool. Starting brightness per channel is set in the settings; your
#      changes carry over to the next image. Display only - never measured.
#   BACK: every step has a "< Back" button to the previous step (CD68 check <-
#      Iba1 <- GFAP check <- each GFAP box <- review)
#   REVIEW ONE CHANNEL (start option): when you are done, go through all
#      measured images for CD68, Iba1 or GFAP only - keep / exclude / note,
#      edit Iba1 points, or mark images to re-measure (done at the end).
#   IBA1 INTENSITY (optional): after the same background subtraction, over the
#      field minus left-out areas, above the Iba1 threshold (like CD68):
#      % area, mean and intden.
#   CD68 check: you can draw areas to LEAVE OUT (bubble, fold...) - they are
#      not measured for CD68, Iba1 cells inside are not counted, and Iba1
#      density uses the remaining area.
#   GFAP check: you can also exclude ONE region only (e.g. the hilus) -
#      its boxes are skipped and its values left empty ("GFAP excluded" column
#      then says e.g. "CA only"); the other region is measured as normal.; your answers, Iba1 points and box positions are
#      kept. On the CD68 check, "< Back" goes to the previous image.
#   5. Review window: GO BACK to the previous image, REDO the image (count / boxes again), mark Exclude, pick a quick note and/or type your own notes.
#      Excluded images stay in the files (greyed out, left out of the means).
#   6. After EVERY image, saves:
#        "RESULTS - Iba1 GFAP CD68.xlsx"  (laid out like your P21 sheet: tab "All slices", tab "Per mouse" with means of
#            non-excluded slices, and one tab per brain named with its ID)
#        "progress file - used to continue - do not edit.csv"  (same data; lets
#            the script continue where you stopped)
#        "mouse list - ID genotype drug mounting medium.csv"
#        QC_images/  and  Iba1_points/  (file names contain ID_GEN_DRUG_slice)
#
# START: 'Continue where I stopped' skips images already in the results file;
# 'Go to a specific image' lets you pick any image from a list (e.g. to redo
# one - its old result is replaced) and then stop or carry on;
# (same results folder); 'Start from the beginning' moves the old results into a
# folder 'old results backup <date>' (nothing is deleted) and measures everything again. Saved Iba1
# points are re-loaded either way, so you only check them.
#
# Same steps as by hand in ImageJ, so values match manual measurements.

import os, csv, time, jarray, glob, zipfile, math, threading
from java.awt import Color, Font, GraphicsEnvironment
from ij import IJ, ImagePlus, ImageStack, CompositeImage
from ij.process import LUT
from ij.gui import Roi, Overlay, TextRoi, WaitForUserDialog, NonBlockingGenericDialog, \
    GenericDialog, ShapeRoi, PointRoi, RotatedRectRoi
from ij.io import RoiEncoder, RoiDecoder
from ij.measure import ResultsTable, Measurements
from ij.plugin.filter import Analyzer, BackgroundSubtracter, ThresholdToSelection
from ij.process import ColorProcessor, ImageProcessor, Blitter
from ij.plugin.filter import GaussianBlur, MaximumFinder
from ij.plugin import ContrastEnhancer
from java.awt.event import ActionListener, MouseAdapter


class _ShowWindow(ActionListener):
    """Button action: bring a prepared window onto the screen."""
    def __init__(self, imp):
        self.imp = imp

    def actionPerformed(self, event):
        if self.imp is not None:
            self.imp.show()
            w = self.imp.getWindow()
            if w is not None:
                w.toFront()


class _LeaveOut(ActionListener):
    """CD68 check buttons: add the drawn area to the left-out areas, or clear them."""
    def __init__(self, view, state, refresh, add):
        self.view, self.state, self.refresh, self.add = view, state, refresh, add

    def actionPerformed(self, event):
        if self.add:
            r = self.view.getRoi()
            if r is None or not r.isArea():
                IJ.showMessage("Leave out an area", "First draw around the area on the CD68 image\n"
                               "(freehand, polygon or rectangle tool), then press the button.")
                return
            new = ShapeRoi(r)
            if self.state["roi"] is not None:
                new = getattr(ShapeRoi(self.state["roi"]), "or")(new)
            self.state["roi"] = new
            self.view.deleteRoi()
        else:
            self.state["roi"] = None
        self.refresh()


def merge_points(a, b):
    """One PointRoi with the points of a and b (either may be None)."""
    xs, ys = [], []
    for r in (a, b):
        if isinstance(r, PointRoi):
            p = r.getFloatPolygon()
            xs += [p.xpoints[i] for i in range(p.npoints)]
            ys += [p.ypoints[i] for i in range(p.npoints)]
    if not xs:
        return None
    nr = PointRoi(jarray.array(xs, "f"), jarray.array(ys, "f"), len(xs))
    src = a if isinstance(a, PointRoi) else b
    try:
        nr.setPointType(src.getPointType())
        nr.setSize(src.getSize())
        nr.setStrokeColor(src.getStrokeColor())
    except Exception:
        pass
    return nr


def show_markers(view, state):
    """Put hidden markers back (plus any you clicked while they were hidden)."""
    if state.get("hidden"):
        merged = merge_points(state.get("stored"), view.getRoi())
        if merged is not None:
            view.setRoi(merged)
        state["hidden"], state["stored"] = False, None


class _HideMarkers(ActionListener):
    """Iba1 window: hide / show the cell markers. Hidden points are kept aside and still counted."""
    def __init__(self, view, state):
        self.view, self.state = view, state

    def actionPerformed(self, event):
        if self.state.get("hidden"):
            show_markers(self.view, self.state)
        else:
            r = self.view.getRoi()
            if not isinstance(r, PointRoi):
                return
            self.state["stored"], self.state["hidden"] = r, True
            self.view.deleteRoi()
        self.view.updateAndDraw()
        try:
            event.getSource().setLabel("Show markers" if self.state["hidden"] else "Hide markers")
        except Exception:
            pass


def remove_nearest_point(view, x, y, max_px):
    """Delete the marker nearest to (x, y) if it is within max_px image pixels."""
    r = view.getRoi()
    if not isinstance(r, PointRoi):
        return False
    poly = r.getFloatPolygon()
    best, bd = -1, max_px * max_px
    for i in range(poly.npoints):
        dd = (poly.xpoints[i] - x) ** 2 + (poly.ypoints[i] - y) ** 2
        if dd <= bd:
            best, bd = i, dd
    if best < 0:
        return False
    xs = [poly.xpoints[i] for i in range(poly.npoints) if i != best]
    ys = [poly.ypoints[i] for i in range(poly.npoints) if i != best]
    if not xs:
        view.deleteRoi()
        return True
    nr = PointRoi(jarray.array(xs, "f"), jarray.array(ys, "f"), len(xs))
    try:
        nr.setPointType(r.getPointType())
        nr.setSize(r.getSize())
    except Exception:
        pass
    nr.setStrokeColor(r.getStrokeColor())
    view.setRoi(nr)
    return True


class _RemoveClicks(MouseAdapter):
    """While 'remove mode' is on, a click deletes the nearest marker instead of adding one."""
    def __init__(self, view, state):
        self.view, self.state = view, state

    def mousePressed(self, e):
        if not self.state.get("remove"):
            return
        c = self.view.getCanvas()
        mag = c.getMagnification() if c is not None else 1.0
        remove_nearest_point(self.view, c.offScreenXD(e.getX()), c.offScreenYD(e.getY()), max(6.0, 12.0 / mag))


class _RemoveMode(ActionListener):
    """Iba1 window button: toggle remove mode (hand tool, so clicks do not add points)."""
    def __init__(self, view, state):
        self.view, self.state = view, state
        c = view.getCanvas()
        if c is not None:
            c.addMouseListener(_RemoveClicks(view, state))

    def actionPerformed(self, event):
        if self.state.get("hidden"):
            show_markers(self.view, self.state)
        self.state["remove"] = not self.state.get("remove")
        IJ.setTool("hand" if self.state["remove"] else "multipoint")
        try:
            event.getSource().setLabel("REMOVE MODE ON - click to switch back to adding"
                                       if self.state["remove"] else "Remove mode (click a marker to delete it)")
        except Exception:
            pass
        w = self.view.getWindow()
        if w is not None:
            w.toFront()


class _PointsButton(ActionListener):
    """Button action for the Iba1 window: clear all points (count by hand) or
    put the automatic suggestions back."""
    def __init__(self, view, pts, state, value, mstate=None):
        self.view, self.pts, self.state, self.value, self.mstate = view, pts, state, value, mstate

    def actionPerformed(self, event):
        IJ.setTool("multipoint")
        if self.mstate is not None:          # hidden markers are replaced too
            self.mstate["hidden"], self.mstate["stored"], self.mstate["remove"] = False, None, False
        if self.pts is None:
            self.view.deleteRoi()
        else:
            self.view.setRoi(self.pts.clone())
        self.state["cleared"] = self.value
        w = self.view.getWindow()
        if w is not None:
            w.toFront()


from java.util import Arrays
from loci.formats import ImageReader, MetadataTools
from loci.plugins import BF
from loci.plugins.in import ImporterOptions

try:
    inDir
    IN_FIJI = True
except NameError:  # running outside the Fiji script editor (automated testing)
    IN_FIJI = False
    import sys
    inDir, outDir = sys.argv[1], sys.argv[2]
    doCD68 = doGFAP = True
    doIba1Int = os.environ.get("CD68GFAP_TEST_NOIBA1INT") is None
    thrIba1 = int(os.environ.get("CD68GFAP_TEST_THRIBA1", "40"))
    iba1Mode = os.environ.get("CD68GFAP_TEST_IBA1", "Suggest cells automatically - I check and edit")
    rollingRadius, thrCD68, thrGFAP = 50, 20, 30
    boxW_px, boxH_px = 100, 200
    boxAngle = float(os.environ.get("CD68GFAP_TEST_ANGLE", "0"))
    region1Name, region2Name, boxesPerRegion = "DG", "CA", 2
    review = False
    showRawCD68 = True
    dapiStrength, iba1Strength, gfapStrength, cd68Strength = 40, 100, 100, 100
    iba1Range, dapiRange, gfapRange, cd68Range = "118-250", "", "", ""
    startMode = os.environ.get("CD68GFAP_TEST_START", "Continue where I stopped")
    skipStr = "_F0,_F1,_F2,_F3,_F4,FusionStitcher,overview"

# ---- display settings: kept in a separate window (remembered by Fiji) so the start window stays short
ADV = [("boxAngle", "Starting box angle (degrees, 0 = upright; you can rotate each box)", 0.0),
       ("dapiStrength", "Display brightness - DAPI (%)", 40), ("iba1Strength", "Display brightness - Iba1 (%)", 100),
       ("gfapStrength", "Display brightness - GFAP (%)", 100), ("cd68Strength", "Display brightness - CD68 (%)", 100),
       ("iba1Range", "Iba1 starting display range (min-max; empty = automatic)", "118-250"),
       ("dapiRange", "DAPI starting display range (min-max; empty = automatic)", ""),
       ("gfapRange", "GFAP starting display range (min-max; empty = automatic)", ""),
       ("cd68Range", "CD68 starting display range, after background subtraction (empty = automatic)", ""),
       ("skipStr", "Skip files whose name contains (comma-separated)", "_F0,_F1,_F2,_F3,_F4,FusionStitcher,overview")]
if IN_FIJI:
    from ij import Prefs
    for name_, lab_, dflt_ in ADV:
        if isinstance(dflt_, basestring):
            globals()[name_] = str(Prefs.getString("iba1gfapcd68." + name_, dflt_))
        else:
            v_ = Prefs.get("iba1gfapcd68." + name_, float(dflt_))
            globals()[name_] = float(v_) if isinstance(dflt_, float) else int(round(v_))
    if advSettings:
        gd = GenericDialog("Display settings")
        for name_, lab_, dflt_ in ADV:
            if isinstance(dflt_, basestring):
                gd.addStringField(lab_, globals()[name_], 40)
            else:
                gd.addNumericField(lab_, globals()[name_], 0)
        gd.addMessage("These are remembered for next time.")
        gd.showDialog()
        if gd.wasCanceled():
            raise SystemExit
        for name_, lab_, dflt_ in ADV:
            if isinstance(dflt_, basestring):
                globals()[name_] = gd.getNextString()
            else:
                v_ = gd.getNextNumber()
                globals()[name_] = float(v_) if isinstance(dflt_, float) else int(round(v_))
            Prefs.set("iba1gfapcd68." + name_, str(globals()[name_]))

inDir, outDir = str(inDir), str(outDir)
HEADLESS = GraphicsEnvironment.isHeadless()
NO_DIALOGS = HEADLESS or bool(os.environ.get("CD68GFAP_TEST"))  # only for automated testing
SKIP = [s.strip().lower() for s in skipStr.split(",") if s.strip()]
QC_DIR = os.path.join(outDir, "QC_images")
PTS_DIR = os.path.join(outDir, "Iba1_points")
LEFTOUT_DIR = os.path.join(outDir, "CD68_left_out_areas")
for d in (QC_DIR, PTS_DIR, LEFTOUT_DIR):
    if not os.path.isdir(d):
        os.makedirs(d)
STAMP = time.strftime("%Y-%m-%d_%H%M")
# Same file names every run, so "Continue where I stopped" can find them.
XLSX_PATH = os.path.join(outDir, "RESULTS - Iba1 GFAP CD68.xlsx")              # open this one
CSV_PATH = os.path.join(outDir, "progress file - used to continue - do not edit.csv")
OLD_NAMES = [(os.path.join(outDir, "Iba1_GFAP_CD68_results.xlsx"), XLSX_PATH),     # names used by
             (os.path.join(outDir, "Iba1_GFAP_CD68_results.csv"), CSV_PATH),       # earlier versions
             (os.path.join(outDir, "mouse_info.csv"),
              os.path.join(outDir, "mouse list - ID genotype drug mounting medium.csv"))]
for old_, new_ in OLD_NAMES:
    if os.path.exists(old_) and not os.path.exists(new_):
        os.rename(old_, new_)
GOTO = str(startMode).lower().startswith("go to")
REVIEW = str(startMode).lower().startswith("review")
EDITMICE = str(startMode).lower().startswith("edit mouse")
CONTINUE = str(startMode).lower().startswith("continue") or GOTO or REVIEW or EDITMICE   # these keep the existing results
MOUSE_CSV = os.path.join(outDir, "mouse list - ID genotype drug mounting medium.csv")
MEAS = Measurements.AREA | Measurements.MEAN | Measurements.INTEGRATED_DENSITY | \
       Measurements.AREA_FRACTION | Measurements.LIMIT

IBA1_AUTO = str(iba1Mode).lower().startswith("suggest")
doIba1 = not str(iba1Mode).lower().startswith("do not")
REGIONS = [region1Name, region2Name]
REGION_COLORS = [Color.orange, Color.cyan]
CD68_CHOICES = ["Looks fine - keep",
                "Exclude CD68 only (keep Iba1 count and GFAP for this image)",
                "Exclude the whole image (skip Iba1 and GFAP)"]
IBA1_CHOICES = ["Looks fine - keep my count",
                "Exclude Iba1 only (keep CD68 % area and GFAP for this image)",
                "Exclude the whole image (skip GFAP)"]
GFAP_CHOICES = ["Looks fine - place the boxes",
                "Exclude GFAP only (keep CD68 and Iba1 for this image)",
                "Exclude the whole image"]
QUICK_NOTES = ["(none)", "bubble", "fold", "tear", "out of focus", "wrong region / edge of tissue",
               "weak staining", "high background", "debris / autofluorescence"]
BOXES = [("%s %d" % (REGIONS[r], i + 1), r) for r in range(len(REGIONS)) for i in range(boxesPerRegion)]


# ================================================================ mouse info
MOUNTANTS = ["Fluoromount-G", "GBI", "Fluoroshield"]


def mouse_id(folder):
    """Mouse ID = first word of the folder name ('3015 mut drug gbi' -> '3015')."""
    parts = folder.replace("_", " ").split()
    return parts[0] if parts else folder


def guess_from_folder(folder):
    """Pre-fill genotype / drug / mountant from words in the folder name."""
    w = [x.lower() for x in folder.replace("_", " ").replace("-", " ").split()]
    gen = "MUT" if ("mut" in w or "mutant" in w) else ("WT" if "wt" in w else "")
    drug = "DRUG" if ("drug" in w or "tak" in w) else \
        ("CNT" if any(x in w for x in ("cnt", "ctrl", "control", "veh", "vehicle")) else "")
    return gen, drug, guess_mountant(folder)


def guess_mountant(name):
    """Mounting medium from words in a folder or file name ('' if none)."""
    w = [x.lower() for x in name.replace("_", " ").replace("-", " ").split()]
    if "gbi" in w:
        return "GBI"
    if any(x in w for x in ("fluoroshield", "fluroshield", "flouroshield", "fs")):
        return "Fluoroshield"
    if any(x in w for x in ("fluoromount", "fluromount", "flouromount", "fluoro", "fluro", "flouro",
                            "fluor", "fm", "fmg")):
        return "Fluoromount-G"
    return ""


def mountant_for(mid, folder, fname):
    """Mounting medium of ONE image: what you set for its folder ('Edit mouse details'),
    else a mountant word in the file name, else in the folder name, else the one entered
    for the mouse. So '3178 wt drug gbi' and '3178 wt drug fluro' are kept apart."""
    return (FOLDER_MNT.get(folder) or guess_mountant(fname) or guess_mountant(folder)
            or MICE.get(mid, ("", "", ""))[2])


FOLDER_MNT_CSV = os.path.join(outDir, "mounting medium per folder - set by you.csv")


def load_folder_mnt():
    out = {}
    if os.path.exists(FOLDER_MNT_CSV):
        f = open(FOLDER_MNT_CSV, "rb")
        for r in csv.DictReader(f):
            if r.get("FOLDER") and r.get("MOUNTANT"):
                out[r["FOLDER"]] = r["MOUNTANT"]
        f.close()
    return out


def save_folder_mnt():
    f = open(FOLDER_MNT_CSV, "wb")
    w = csv.writer(f)
    w.writerow(["FOLDER", "MOUNTANT"])
    for k in sorted(FOLDER_MNT):
        w.writerow([k, FOLDER_MNT[k]])
    f.close()


FOLDER_MNT = load_folder_mnt()


def load_mice():
    info = {}
    if os.path.exists(MOUSE_CSV):
        f = open(MOUSE_CSV, "rb")
        for r in csv.DictReader(f):
            if r.get("ID"):
                info[r["ID"].strip()] = (r.get("GEN", "").strip(), r.get("DRUG", "").strip(),
                                         (r.get("MOUNTANT") or "").strip())
        f.close()
    return info


def save_mice(info):
    f = open(MOUSE_CSV, "wb")
    w = csv.writer(f)
    w.writerow(["ID", "GEN", "DRUG", "MOUNTANT"])
    for k in sorted(info):
        w.writerow([k] + list(info[k]))
    f.close()


MICE = load_mice()


def mouse_info(mid, folder):
    """(GEN, DRUG, MOUNTANT) for a mouse; asked once, remembered in the mouse list file."""
    if mid in MICE and all(MICE[mid]):
        return MICE[mid]
    known = MICE.get(mid, ("", "", ""))
    guess = guess_from_folder(folder)
    gen0, drug0, mnt0 = [k or g for k, g in zip(known, guess)]
    if NO_DIALOGS:
        return (gen0 or "?", drug0 or "?", mnt0 or "?")
    gd = GenericDialog("New mouse: " + mid)
    gd.addMessage("Mouse " + mid + "   (folder: " + folder + ")\n"
                  "Pre-filled from the folder name - please check:")
    gd.addChoice("Genotype", ["WT", "MUT"], gen0 if gen0 in ("WT", "MUT") else "WT")
    gd.addChoice("Drug", ["CNT", "DRUG"], drug0 if drug0 in ("CNT", "DRUG") else "CNT")
    gd.addChoice("Mounting medium", MOUNTANTS, mnt0 if mnt0 in MOUNTANTS else MOUNTANTS[0])
    gd.addStringField("...or type genotype (optional)", "", 12)
    gd.addStringField("...or type drug (optional)", "", 12)
    gd.addStringField("...or type mounting medium (optional)", "", 12)
    gd.showDialog()
    if gd.wasCanceled():
        raise SystemExit
    gen, drug, mnt = gd.getNextChoice(), gd.getNextChoice(), gd.getNextChoice()
    g2, d2, m2 = gd.getNextString().strip(), gd.getNextString().strip(), gd.getNextString().strip()
    MICE[mid] = (g2 or gen, d2 or drug, m2 or mnt)
    save_mice(MICE)
    return MICE[mid]


# ================================================================ image helpers
def find_ims(folder):
    out = []
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for f in sorted(files):
            low = f.lower()
            if low.endswith(".ims") and not any(s in low for s in SKIP):
                out.append(os.path.join(root, f))
    return out


def channel_names(path):
    r = ImageReader()
    meta = MetadataTools.createOMEXMLMetadata()
    r.setMetadataStore(meta)
    r.setId(path)
    names = [str(meta.getChannelName(0, c)) for c in range(r.getSizeC())]
    r.close()
    return names


def open_channels(path):
    names = channel_names(path)
    opts = ImporterOptions()
    opts.setId(path)
    opts.setSplitChannels(True)
    opts.setColorMode(ImporterOptions.COLOR_MODE_GRAYSCALE)
    opts.setQuiet(True)
    imps = BF.openImagePlus(opts)
    chans = {}
    for i, imp in enumerate(imps):
        key = names[i].split(" - ")[-1].strip() if i < len(names) else "C%d" % i
        chans[key] = imp
    return chans, names


def subtract_background(imp):
    """Same as Process > Subtract Background..., rolling=radius, default options."""
    out = imp.duplicate()
    BackgroundSubtracter().rollingBallBackground(
        out.getProcessor(), float(rollingRadius), False, False, False, True, True)
    return out


def measure(imp, lower, roi=None):
    ip = imp.getProcessor()
    ip.setThreshold(lower, 65535, ImageProcessor.NO_LUT_UPDATE)
    if roi is not None:
        imp.setRoi(roi)
    else:
        imp.deleteRoi()
    rt = ResultsTable()
    Analyzer(imp, MEAS, rt).measure()
    res = dict(Area=rt.getValue("Area", 0), Mean=rt.getValue("Mean", 0),
               IntDen=rt.getValue("IntDen", 0), PctArea=rt.getValue("%Area", 0),
               RawIntDen=rt.getValue("RawIntDen", 0))
    imp.deleteRoi()
    return res


def iba1_intensity(iba_raw, leftout):
    """Iba1 over the whole field minus left-out areas, after background subtraction
    (same rolling ball as CD68), only pixels above the Iba1 threshold: % area, mean, intden."""
    w, h = iba_raw.getWidth(), iba_raw.getHeight()
    keep = kept_roi(w, h, leftout)
    ib = subtract_background(iba_raw)
    mt = measure(ib, max(thrIba1, 0), keep)
    res = {"Iba1int_AREA_pct": mt["PctArea"], "Iba1int_thr_mean": mt["Mean"],
           "Iba1int_thr_intden": mt["IntDen"], "Thr_Iba1": thrIba1}
    close(ib)
    return res


def to8bit(ip, lo_pct=0.5, hi_pct=99.8):
    p = ip.duplicate().convertToFloat()
    pix = sorted(p.getPixels())
    n = len(pix)
    lo, hi = pix[int(n * lo_pct / 100.0)], pix[min(n - 1, int(n * hi_pct / 100.0))]
    if hi <= lo:
        hi = lo + 1
    p.setMinAndMax(lo, hi)
    return p.convertToByte(True)


def rgb(title, red=None, green=None, blue=None, like=None):
    w, h = like.getWidth(), like.getHeight()
    zero = jarray.zeros(w * h, "b")
    cp = ColorProcessor(w, h)
    cp.setRGB(red.getPixels() if red else zero, green.getPixels() if green else zero,
              blue.getPixels() if blue else zero)
    out = ImagePlus(title, cp)
    out.setCalibration(like.getCalibration())
    return out


def threshold_outline(imp, lower, roi=None):
    ip = imp.getProcessor().duplicate()
    ip.setThreshold(lower, 65535, ImageProcessor.NO_LUT_UPDATE)
    sel = ThresholdToSelection.run(ImagePlus("tmp", ip))
    if sel is not None and roi is not None:
        sel = getattr(ShapeRoi(sel), "and")(ShapeRoi(roi))
    return sel


def kept_roi(w, h, leftout):
    """The whole field minus the left-out areas (None = whole field)."""
    if leftout is None:
        return None
    return getattr(ShapeRoi(Roi(0, 0, w, h)), "not")(ShapeRoi(leftout))


def roi_area_um2(imp, roi):
    imp.setRoi(roi)
    a = imp.getStatistics(Measurements.AREA).area
    imp.deleteRoi()
    return a


def add_leftout(ov, leftout):
    if leftout is not None:
        r = leftout.clone()
        r.setStrokeColor(Color.red)
        r.setStrokeWidth(3)
        ov.add(r)


def points_outside(pts, leftout):
    """Drop points that fall inside the left-out areas."""
    if pts is None or leftout is None:
        return pts
    poly = pts.getFloatPolygon()
    xs, ys = [], []
    for i in range(poly.npoints):
        if not leftout.contains(int(poly.xpoints[i]), int(poly.ypoints[i])):
            xs.append(poly.xpoints[i])
            ys.append(poly.ypoints[i])
    if not xs:
        return None
    return PointRoi(jarray.array(xs, "f"), jarray.array(ys, "f"), len(xs))


def add_label(ov, text, x, y, size=18, color=Color.yellow):
    t = TextRoi(x, y, text, Font("SansSerif", Font.BOLD, size))
    t.setStrokeColor(color)
    ov.add(t)


def box_roi(cx, cy, angle_deg, color=None):
    """Fixed-size box (boxW_px x boxH_px) centred at (cx, cy), rotated by angle_deg.
    angle 0 = upright (height vertical); positive = clockwise."""
    a = math.radians(angle_deg + 90.0)       # direction of the box's long (height) axis
    dx, dy = math.cos(a) * boxH_px / 2.0, math.sin(a) * boxH_px / 2.0
    r = RotatedRectRoi(cx - dx, cy - dy, cx + dx, cy + dy, float(boxW_px))
    if color is not None:
        r.setStrokeColor(color)
        r.setStrokeWidth(2)
    return r


def box_geometry(roi):
    """(cx, cy, angle_deg) of a box the user moved/rotated."""
    if isinstance(roi, RotatedRectRoi):
        x1, y1, x2, y2, w = roi.getParams()
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1)) - 90.0
        while ang <= -90.0:
            ang += 180.0
        while ang > 90.0:
            ang -= 180.0
        return (x1 + x2) / 2.0, (y1 + y2) / 2.0, ang
    b = roi.getBounds()  # any other selection: keep its centre, upright
    return b.x + b.width / 2.0, b.y + b.height / 2.0, 0.0


def place_box(view, geom, name, color, placed_overlay, back_label=None):
    """User moves/rotates a box; it always ends up at the fixed size.
    Returns (geom, nav): nav = +1 next, -1 back, 0 cancel."""
    if NO_DIALOGS or view is None:
        return geom, 1
    view.setOverlay(placed_overlay)
    view.setRoi(box_roi(geom[0], geom[1], geom[2], color))
    gd = NonBlockingGenericDialog("Place box: " + name)
    gd.addMessage("Box: " + name + "\n\n"
                  "MOVE: drag from inside the box.\n"
                  "ROTATE: drag one of the two END handles (small squares\n"
                  "  at the short ends) around the centre.\n"
                  "  Or: Edit > Selection > Rotate... and type an angle.\n"
                  "The size is reset to %d x %d pixels afterwards, so\n"
                  "accidental stretching does not matter.\n\n"
                  "Use the DAPI (blue) layer as your guide.\n"
                  "Click Next when it is in place." % (boxW_px, boxH_px) + VIEW_TIP)
    if back_label:
        gd.enableYesNoCancel("Next  >", back_label)
    else:
        gd.setOKLabel("Next  >")
    gd.showDialog()
    r = view.getRoi()
    if r is not None:
        geom = box_geometry(r)
    if gd.wasCanceled():
        return geom, 0
    if back_label and not gd.wasOKed():
        return geom, -1
    return geom, 1


def why_text(reason, note):
    return "; ".join([x for x in ([reason] if reason != QUICK_NOTES[0] else []) + ([note] if note else [])])


def _sorted_pixels(fp):
    a = fp.getPixels()[:]
    Arrays.sort(a)
    return a


def suggest_iba1(iba_imp, sigma=8.0, frac=0.6):
    """Automatic suggestions for Iba1+ cell bodies (you check and edit them).
    Background subtraction -> difference of Gaussians (8 / 24 px) to find
    soma-sized bright blobs -> local maxima above the noise -> keep only maxima
    that are bright (> 60% of the 99.5th percentile of the smoothed image)."""
    ip = iba_imp.getProcessor().convertToFloat()
    BackgroundSubtracter().rollingBallBackground(ip, float(rollingRadius), False, False, False, True, True)
    a = _sorted_pixels(ip)
    med = a[len(a) // 2]
    dev = ip.duplicate()
    dev.add(-med)
    dev.abs()
    d = _sorted_pixels(dev)
    noise = 1.4826 * d[len(d) // 2]
    g1 = ip.duplicate()
    GaussianBlur().blurGaussian(g1, sigma, sigma, 0.002)
    g3 = ip.duplicate()
    GaussianBlur().blurGaussian(g3, 3 * sigma, 3 * sigma, 0.002)
    dog = g1.duplicate()
    dog.copyBits(g3, 0, 0, Blitter.SUBTRACT)
    sp = _sorted_pixels(g1)
    thr = frac * sp[int(len(sp) * 0.995)]
    mx = MaximumFinder().getMaxima(dog, float(max(noise, 1.0)), True, True)
    xs, ys = [], []
    for i in range(mx.npoints):
        if g1.getPixelValue(mx.xpoints[i], mx.ypoints[i]) > thr:
            xs.append(mx.xpoints[i])
            ys.append(mx.ypoints[i])
    if not xs:
        return None
    return PointRoi(jarray.array(xs, "i"), jarray.array(ys, "i"), len(xs))


def _match(auto, final, maxdist=6.0):
    """How many suggested points you kept, added and removed."""
    if auto is None or final is None:
        return 0, (final.size() if final is not None else 0), (auto.size() if auto is not None else 0)
    ap = auto.getFloatPolygon()
    fp = final.getFloatPolygon()
    used, kept = set(), 0
    for j in range(fp.npoints):
        best, bi = maxdist * maxdist, -1
        for i in range(ap.npoints):
            if i in used:
                continue
            dd = (ap.xpoints[i] - fp.xpoints[j]) ** 2 + (ap.ypoints[i] - fp.ypoints[j]) ** 2
            if dd <= best:
                best, bi = dd, i
        if bi >= 0:
            used.add(bi)
            kept += 1
    return kept, fp.npoints - kept, ap.npoints - kept


def method_file(points_path):
    return points_path[:-4] + "__method.txt"


def read_method(points_path, prior=""):
    """How the saved points were made: 'counted by hand' or 'auto-suggested, checked by hand'."""
    try:
        f = open(method_file(points_path))
        m = f.read().strip()
        f.close()
        if m:
            return m
    except Exception:
        pass
    p = (prior or "").lower()
    if "auto" in p and "cleared" not in p:
        return AUTO_METHOD
    if "hand" in p:
        return HAND_METHOD
    return "saved points (method not recorded)"


def save_points(r, points_path, method):
    RoiEncoder.save(r, points_path)
    try:
        f = open(method_file(points_path), "w")
        f.write(method)
        f.close()
    except Exception:
        pass


HAND_METHOD, AUTO_METHOD = "counted by hand", "auto-suggested, checked by hand"


def count_iba1(iba_imp, dapi_imp, points_path, old_points_paths, title, remembered=None, back_label=None,
               leftout=None, prior_method=""):
    """Returns (count, PointRoi, info dict). info["nav"] = +1 (next) or -1 (back)."""
    info = dict(method="", suggested="", added="", removed="", choice=0, why="", nav=1,
                reason=QUICK_NOTES[0], note="")
    remembered = remembered or {}
    was_cleared = (remembered.get("info") or {}).get("cleared", False)
    info["cleared"] = was_cleared
    pts, loaded_saved = None, False
    for p in ([points_path] if was_cleared else [points_path] + old_points_paths):
        if os.path.exists(p):
            try:
                pts = RoiDecoder.open(p)
                info["method"] = read_method(p, prior_method)
                loaded_saved = True
                break
            except Exception:
                pass
    auto = None
    if pts is None and was_cleared:
        info["method"] = HAND_METHOD
    elif pts is None:
        if IBA1_AUTO:
            auto = points_outside(suggest_iba1(iba_imp), leftout)
            pts = auto
            info["method"] = AUTO_METHOD
            info["suggested"] = auto.size() if auto is not None else 0
        else:
            info["method"] = HAND_METHOD
    pts = points_outside(pts, leftout)
    if NO_DIALOGS:
        if auto is not None:
            info["added"], info["removed"] = 0, 0
        if os.environ.get("CD68GFAP_TEST_IBA1EXCL") == os.environ.get("CD68GFAP_CURRENT"):   # automated test only
            info["choice"] = 1
            return None, None, info
        return (pts.size() if pts is not None else None), pts, info
    view = multi_view(title, [(iba_imp, "Iba1", Color.yellow), (dapi_imp, "DAPI", Color.blue)])
    if leftout is not None:
        lov = Overlay()
        add_leftout(lov, leftout)
        view.setOverlay(lov)
    view.show()
    IJ.setTool("multipoint")
    if pts is not None:
        view.setRoi(pts.clone())     # a copy, so the suggestions stay as they were (for added/removed)
    if auto is not None:
        msg = ("%d cells were suggested automatically (marked).\n\n"
               "CLICK on a cell to add one that was missed.\n"
               "REMOVE a wrong one: Ctrl+click (or Alt+click) exactly on it,\n"
               "  or press 'Remove mode' and click near it.\n"
               "'Hide markers' hides the marks so you can see the cells (they still count).\n\n"
               "To count everything yourself instead: press the button\n"
               "'Remove ALL points - count myself', then click every cell.\n\n"
               "Zoom with + / -.  Click Next when finished." % auto.size())
    elif loaded_saved:
        msg = ("Your points from an earlier count were loaded - check/edit them.\n"
               "Click to add. Remove: Ctrl+click on it, or 'Remove mode' + click near it.\n"
               "'Remove ALL points - count myself' clears them all.\n\nClick Next when finished.")
    else:
        msg = ("Click once on each Iba1+ cell body (multi-point tool).\n"
               "Remove: Ctrl+click on it, or 'Remove mode' + click near it; zoom with + / -.\n\n"
               "Click Next when finished.")
    if leftout is not None:
        msg += "\n\nRED outline = area left out at the CD68 check: cells inside it are not counted."
    cg = NonBlockingGenericDialog("Count + check Iba1")
    cg.addMessage(msg + "\n\nIf this image's Iba1 has an artifact (bubble, fold, debris,\n"
                  "out of focus, weak staining), choose an exclude option below\n"
                  "- you do not need to count first." + VIEW_TIP)
    start_pts = pts.clone() if pts is not None else None

    marker_state = {"hidden": False, "remove": False, "stored": None}

    def n_points():
        r_ = view.getRoi()
        k_ = r_.size() if isinstance(r_, PointRoi) else 0
        st_ = marker_state.get("stored")
        if marker_state.get("hidden") and isinstance(st_, PointRoi):
            k_ += st_.size()
        return k_

    cg.addMessage("CELLS COUNTED:  %d" % n_points() + " " * 25, Font("SansSerif", Font.BOLD, 18), Color.blue)
    counter = cg.getMessage()
    counting = [True]

    def update_counter():           # live counter while you click
        last = -1
        while counting[0]:
            try:
                k = n_points()
                if k != last:
                    counter.setText("CELLS COUNTED:  %d" % k)
                    last = k
            except Exception:
                pass
            time.sleep(0.3)

    threading.Thread(target=update_counter).start()
    cg.addButton("Hide markers", _HideMarkers(view, marker_state))
    cg.addButton("Remove mode (click a marker to delete it)", _RemoveMode(view, marker_state))
    cg.addButton("Remove ALL points - count myself", _PointsButton(view, None, info, True, marker_state))
    if start_pts is not None:
        cg.addButton("Undo: put the %s back" % ("suggestions" if auto is not None else "loaded points"),
                     _PointsButton(view, start_pts, info, was_cleared, marker_state))
    cg.addRadioButtonGroup("Iba1 in this image", IBA1_CHOICES, 3, 1,
                           IBA1_CHOICES[remembered.get("choice", 0)])
    cg.addChoice("Reason (if excluded)", QUICK_NOTES, remembered.get("reason", QUICK_NOTES[0]))
    cg.addStringField("Note", remembered.get("note", ""), 35)
    if back_label:
        cg.enableYesNoCancel("Next  >", back_label)
    else:
        cg.setOKLabel("Next  >")
    try:
        cg.showDialog()
    finally:
        counting[0] = False
    if cg.wasCanceled():
        close(view)
        raise SystemExit
    info["choice"] = IBA1_CHOICES.index(cg.getNextRadioButton())
    info["reason"], info["note"] = cg.getNextChoice(), cg.getNextString().strip()
    info["why"] = why_text(info["reason"], info["note"])
    if back_label and not cg.wasOKed():
        info["nav"] = -1
    r = view.getRoi()
    if marker_state.get("remove"):
        IJ.setTool("multipoint")
    if marker_state.get("hidden"):          # markers back (incl. any clicked while hidden)
        show_markers(view, marker_state)
        r = view.getRoi()
    if isinstance(r, PointRoi):
        r = points_outside(r, leftout)   # cells inside a left-out area are not counted
    if isinstance(r, PointRoi):          # keep your clicks, also when going back or excluding
        save_points(r, points_path, HAND_METHOD if info["cleared"] else info["method"])
    elif os.path.exists(points_path):
        os.remove(points_path)           # no points left: old points are not loaded again
    if info["choice"] != 0 or info["nav"] == -1:
        close(view)
        return None, (r if isinstance(r, PointRoi) else None), info
    count = None
    if isinstance(r, PointRoi):
        count = r.size()
        save_points(r, points_path, HAND_METHOD if info["cleared"] else info["method"])
        pts = r
    elif r is None:
        count = 0
        pts = None
    if info["cleared"]:
        info["method"] = HAND_METHOD
        info["added"], info["removed"] = "", ""
    elif auto is not None:
        kept, added, removed = _match(auto, pts)
        info["added"], info["removed"] = added, removed
        if kept == 0 and count:
            info["method"] = HAND_METHOD
    if isinstance(pts, PointRoi):
        save_points(pts, points_path, info["method"])
    close(view)
    return count, pts, info


STRENGTH = {"DAPI": dapiStrength, "Iba1": iba1Strength, "GFAP": gfapStrength,
            "GFAP bg-sub": gfapStrength, "CD68 bg-sub": cd68Strength}
LAST_RANGE = {}   # contrast you set by hand is remembered for the next image


def _parse_range(txt):
    try:
        a_, b_ = [float(x) for x in str(txt).replace(" ", "").split("-") if x != ""][:2]
        return (a_, b_) if b_ > a_ else None
    except Exception:
        return None


FIXED_RANGE = dict((k, _parse_range(v)) for k, v in
                   (("Iba1", iba1Range), ("DAPI", dapiRange), ("GFAP", gfapRange), ("CD68 bg-sub", cd68Range))
                   if _parse_range(v))
VIEW_KEYS = {}


def multi_view(title, layers):
    """layers = [(ImagePlus, name, Color), ...] -> one composite image whose
    contrast you can change for every channel (display only - measurements
    always use the original pixel values)."""
    layers = [l for l in layers if l[0] is not None]
    first = layers[0][0]
    st = ImageStack(first.getWidth(), first.getHeight())
    for imp_, name, col in layers:
        st.addSlice(name, imp_.getProcessor().duplicate().convertToFloat())
    im = ImagePlus(title, st)
    im.setDimensions(len(layers), 1, 1)
    im.setCalibration(first.getCalibration())
    comp = CompositeImage(im, CompositeImage.COMPOSITE)
    for i, (imp_, name, col) in enumerate(layers):
        comp.setC(i + 1)
        comp.setChannelLut(LUT.createLutFromColor(col))
        if name in LAST_RANGE:
            lo, hi = LAST_RANGE[name]
        elif name in FIXED_RANGE:
            lo, hi = FIXED_RANGE[name]
        else:
            a_ = _sorted_pixels(imp_.getProcessor().convertToFloat())
            lo, p = a_[int(len(a_) * 0.005)], a_[int(len(a_) * 0.998)]
            strength = STRENGTH.get(name, 100)
            hi = lo + (p - lo) * 100.0 / strength if strength > 0 else lo + (p - lo) * 1000.0
        comp.setDisplayRange(lo, max(hi, lo + 1))
    comp.setC(1)
    comp.updateAndDraw()
    VIEW_KEYS[comp] = [name for (imp_, name, col) in layers]
    return comp


def remember_contrast(comp):
    """Store the contrast of each channel so the next image opens the same way."""
    names = VIEW_KEYS.pop(comp, None)
    if not names or NO_DIALOGS or names == ["CD68 raw"]:   # original CD68 view: auto contrast every time
        return
    cur = comp.getC()
    for i, name in enumerate(names):
        comp.setC(i + 1)
        LAST_RANGE[name] = (comp.getDisplayRangeMin(), comp.getDisplayRangeMax())
    comp.setC(cur)


VIEW_TIP = ("\n\nCONTRAST: Image > Adjust > Brightness/Contrast (Ctrl+Shift+C);\n"
            "the c slider under the image picks the channel.\n"
            "Show/hide channels: Image > Color > Channels Tool (Ctrl+Shift+Z).\n"
            "Your contrast is kept for the next image (display only).")


def show(imp):
    if not HEADLESS:
        imp.show()


def close(imp):
    if imp is not None:
        remember_contrast(imp)
        imp.changes = False
        imp.close()


# ================================================================ minimal .xlsx writer
def _col(c):
    s = ""
    c += 1
    while c:
        c, rem = divmod(c - 1, 26)
        s = chr(65 + rem) + s
    return s


def _esc(s):
    return (unicode(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="1"><numFmt numFmtId="164" formatCode="0.000"/></numFmts>
<fonts count="3"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font><font><i/><sz val="11"/><color rgb="FF999999"/><name val="Calibri"/></font></fonts>
<fills count="8"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFDEEAF6"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFEAD1DC"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFE2EFDA"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF2F2F2"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFCE4D6"/></patternFill></fill></fills>
<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"/><right style="thin"/><top style="thin"/><bottom style="thin"/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="10">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="1" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="1" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="1" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center"/></xf>
<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>
<xf numFmtId="164" fontId="1" fillId="6" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1"/>
<xf numFmtId="164" fontId="2" fillId="7" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1"/>
<xf numFmtId="0" fontId="1" fillId="6" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>"""
# style ids: 1 blue header, 2 yellow header, 3 pink header, 4 green header,
#            5 merged ID cell, 6 number, 7 mean row number, 8 excluded row, 9 mean row text


def _sheet_xml(sheet):
    cells, merges, widths = sheet["cells"], sheet["merges"], sheet["widths"]
    rows = {}
    for (r, c), v in cells.items():
        rows.setdefault(r, []).append((c, v))
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
           '<sheetViews><sheetView workbookViewId="0"><pane ySplit="2" topLeftCell="A3" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
           '<cols>']
    for c, w in sorted(widths.items()):
        out.append('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (c + 1, c + 1, w))
    out.append('</cols><sheetData>')
    for r in sorted(rows):
        out.append('<row r="%d">' % (r + 1))
        for c, (val, st) in sorted(rows[r]):
            ref = _col(c) + str(r + 1)
            if val is None or val == "":
                out.append('<c r="%s" s="%d"/>' % (ref, st))
            elif isinstance(val, (int, long, float)) and not isinstance(val, bool):
                out.append('<c r="%s" s="%d"><v>%r</v></c>' % (ref, st, float(val)))
            else:
                out.append('<c r="%s" s="%d" t="inlineStr"><is><t>%s</t></is></c>' % (ref, st, _esc(val)))
        out.append('</row>')
    out.append('</sheetData>')
    if merges:
        out.append('<mergeCells count="%d">' % len(merges))
        for (r1, c1, r2, c2) in merges:
            out.append('<mergeCell ref="%s%d:%s%d"/>' % (_col(c1), r1 + 1, _col(c2), r2 + 1))
        out.append('</mergeCells>')
    out.append('</worksheet>')
    return u"".join(out).encode("utf-8")


def write_xlsx(path, sheets):
    tmp = path + ".tmp"
    z = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
    z.writestr("[Content_Types].xml",
               '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
               '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
               '<Default Extension="xml" ContentType="application/xml"/>'
               '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
               '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
               + "".join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1) for i in range(len(sheets)))
               + '</Types>')
    z.writestr("_rels/.rels",
               '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    z.writestr("xl/workbook.xml",
               '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
               + "".join('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (_esc(s["name"]), i + 1, i + 1) for i, s in enumerate(sheets))
               + '</sheets></workbook>')
    z.writestr("xl/_rels/workbook.xml.rels",
               '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               + "".join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1) for i in range(len(sheets)))
               + '<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>' % (len(sheets) + 1))
    z.writestr("xl/styles.xml", STYLES_XML)
    for i, s in enumerate(sheets):
        z.writestr("xl/worksheets/sheet%d.xml" % (i + 1), _sheet_xml(s))
    z.close()
    try:
        if os.path.exists(path):
            os.remove(path)
        os.rename(tmp, path)
    except Exception:
        IJ.log("   !! Could not overwrite %s (is it open in Excel?). Saved as %s" % (path, tmp))


# ================================================================ results layout
BOXK = [label.replace(" ", "_") for label, r in BOXES]
REGK = [n.replace(" ", "_") for n in REGIONS]   # each region kept separate - no pooled average
# GFAP measurements per box: (Excel label, key part, measure() field) - same set as CD68
GM = [("area", "area", "Area"), ("mean", "mean", "Mean"), ("intden", "intden", "IntDen"),
      ("AREA %", "AREA_pct", "PctArea"), ("rawintden", "rawintden", "RawIntDen")]
# region averages (mean of the boxes within each region; regions are never pooled)
GS = [("AREA %", "AREA_pct"), ("mean", "mean"), ("intden", "intden")]

# Iba1 intensity over the whole field (minus left-out areas), after the same background subtraction
IBA1INT_KEYS = ["Iba1int_AREA_pct", "Iba1int_thr_mean", "Iba1int_thr_intden"]
IBA1INT_LABELS = ["AREA % (above thr)", "mean (above thr)", "intden (above thr)"]
CSV_FIELDS = (["ID", "GEN", "DRUG", "MOUNTANT", "SLICE_NO", "SLICE", "Iba1",
               "CD68_area", "CD68_mean", "CD68_intden", "CD68_AREA_pct", "CD68_rawintden",
               "Iba1_per_um2", "Iba1_per_mm2", "CD68_INTDEN_per_Iba1"]
              + ["GFAP_%s_%s" % (gk, b) for (gl, gk, gf) in GM for b in BOXK]
              + ["GFAP_%s_avg_%s" % (sk, rk) for (sl, sk) in GS for rk in REGK]
              + ["Exclude", "CD68_exclude", "Iba1_exclude", "GFAP_exclude", "Note", "Box_area_um2", "Iba1_method", "Iba1_suggested", "Iba1_added", "Iba1_removed",
                 "File", "Channels", "Field_area_um2", "Box_size_px", "Box_size_um",
                 "Left_out_um2", "Analysed_area_um2"]
              + [f % k for k in BOXK for f in ("Box_%s_centre_x", "Box_%s_centre_y", "Box_%s_angle_deg")]
              + ["Rolling", "Thr_CD68", "Thr_GFAP"] + IBA1INT_KEYS + ["Thr_Iba1"])
NUM_KEYS = (["Iba1", "CD68_area", "CD68_mean", "CD68_intden", "CD68_AREA_pct", "CD68_rawintden",
             "Iba1_per_um2", "Iba1_per_mm2", "CD68_INTDEN_per_Iba1"]
            + ["GFAP_%s_%s" % (gk, b) for (gl, gk, gf) in GM for b in BOXK]
            + ["GFAP_%s_avg_%s" % (sk, rk) for (sl, sk) in GS for rk in REGK]
            + IBA1INT_KEYS)
IBA1_KEYS = ("Iba1", "Iba1_per_um2", "Iba1_per_mm2", "CD68_INTDEN_per_Iba1") + tuple(IBA1INT_KEYS)
CD68_KEYS = ("CD68_area", "CD68_mean", "CD68_intden", "CD68_AREA_pct", "CD68_rawintden", "CD68_INTDEN_per_Iba1")
rows = []


def box_positions(d):
    """One readable text cell: 'DG 1: 512,300,0 | DG 2: ...'."""
    out = []
    for (label, r), k in zip(BOXES, BOXK):
        x = d.get("Box_%s_centre_x" % k, "")
        if x != "":
            out.append("%s: %s,%s,%s deg" % (label, x, d.get("Box_%s_centre_y" % k, ""),
                                             d.get("Box_%s_angle_deg" % k, "")))
    return " | ".join(out)


def mean(vals):
    vals = [v for v in vals if isinstance(v, (int, long, float))]
    return sum(vals) / float(len(vals)) if vals else ""


def sheet_name(name, used):
    """Excel sheet names: max 31 characters, no []:*?/\\ , unique."""
    clean = "".join("_" if ch in '[]:*?/\\' else ch for ch in unicode(name))[:31] or "sheet"
    base, i = clean, 2
    while clean.lower() in used:
        suffix = " (%d)" % i
        clean = base[:31 - len(suffix)] + suffix
        i += 1
    used.add(clean.lower())
    return clean


def slice_sheet(name, rowlist):
    """One sheet with one row per slice, grouped by mouse, with a MEAN row per mouse.
    Returns (sheet, per-mouse means)."""
    nb, nr = len(BOXK), len(REGK)
    # columns A..M follow your P21 sheet, then the GFAP blocks
    cells, merges, widths = {}, [], {}
    head1 = ["ID", "SLICE", "GEN", "DRUG", "Iba1", "CD68", "", "", "", "",
             "Iba1+/area", "cell density= cell per mm^2", "CD68 INTDEN\\Iba1"]
    styles1 = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 3]
    for c, (h, st) in enumerate(zip(head1, styles1)):
        cells[(0, c)] = (h, st)
        cells[(1, c)] = ("", st)
    for c, h in enumerate(["area", "mean", "intden", "AREA %", "rawintden"]):
        cells[(1, 5 + c)] = (h, 1)
    merges.append((0, 5, 0, 9))
    for c in [0, 1, 2, 3, 4, 10, 11, 12]:
        merges.append((0, c, 1, c))
    c = 13
    for (gl, gk, gf) in GM:                       # GFAP per box
        for i, (label, r) in enumerate(BOXES):
            cells[(0, c + i)] = ("GFAP " + gl if i == 0 else "", 4)
            cells[(1, c + i)] = (label, 4)
        merges.append((0, c, 0, c + nb - 1))
        c += nb
    for (sl, sk) in GS:                           # GFAP region averages
        for i, n in enumerate(REGIONS):
            cells[(0, c + i)] = ("GFAP %s - average" % sl if i == 0 else "", 4)
            cells[(1, c + i)] = (n, 4)
        merges.append((0, c, 0, c + nr - 1))
        c += nr
    for i, lab in enumerate(IBA1INT_LABELS):      # Iba1 intensity, whole field
        cells[(0, c + i)] = ("Iba1 above threshold, whole field (background subtracted)" if i == 0 else "", 2)
        cells[(1, c + i)] = (lab, 2)
    merges.append((0, c, 0, c + len(IBA1INT_LABELS) - 1))
    c += len(IBA1INT_LABELS)
    c3 = c
    extra = ["SLICE #", "Mounting medium", "Exclude", "CD68 excluded", "Iba1 excluded", "GFAP excluded", "Note", "Iba1 counting method",
             "GFAP box size (pixels)", "GFAP box size (um)", "GFAP box area (um2)",
             "GFAP boxes: centre x,y (px), angle", "File", "Channels",
             "CD68/Iba1 left-out area (um2)", "CD68/Iba1 analysed area (um2)"]
    for i, h in enumerate(extra):
        cells[(0, c3 + i)] = (h, 1)
        cells[(1, c3 + i)] = ("", 1)
        merges.append((0, c3 + i, 1, c3 + i))
    for cc in range(c3 + len(extra)):
        widths[cc] = 12
    widths[1] = 22; widths[c3 + 1] = 15; widths[c3 + 6] = 30; widths[c3 + 7] = 30; widths[c3 + 8] = 14; widths[c3 + 9] = 14; widths[c3 + 11] = 60; widths[c3 + 12] = 35; widths[c3 + 13] = 40

    def numeric_cols(d):
        return [d.get(k, "") for k in NUM_KEYS]

    def numeric_for_mean(d):
        # a channel excluded for this image -> leave that channel's values out of the mouse mean
        def drop(k):
            return ((d.get("CD68_exclude") == "yes" and k in CD68_KEYS) or
                    (d.get("Iba1_exclude") == "yes" and k in IBA1_KEYS) or
                    (d.get("GFAP_exclude") == "yes" and k.startswith("GFAP_")))
        return ["" if drop(k) else d.get(k, "") for k in NUM_KEYS]

    r = 2
    per_mouse, order = [], []
    for d in rowlist:                      # one group per mouse AND mounting medium
        if (d["ID"], d.get("MOUNTANT", "")) not in order:
            order.append((d["ID"], d.get("MOUNTANT", "")))
    for gkey in order:
        mid = gkey[0]
        block = sorted([d for d in rowlist if (d["ID"], d.get("MOUNTANT", "")) == gkey],
                       key=lambda x: x["SLICE_NO"] if isinstance(x["SLICE_NO"], (int, long, float)) else 9999)
        start = r
        for d in block:
            st = 8 if d["Exclude"] == "yes" else 6
            cells[(r, 0)] = (d["ID"], 5)
            cells[(r, 1)] = (d["SLICE"], 0 if st == 6 else 8)
            cells[(r, 2)] = (d["GEN"], 5)
            cells[(r, 3)] = (d["DRUG"], 5)
            for j, v in enumerate(numeric_cols(d)):
                cells[(r, 4 + j)] = (v, st)
            for i, v in enumerate([d["SLICE_NO"], d.get("MOUNTANT", ""), d["Exclude"], d.get("CD68_exclude", ""),
                                   d.get("Iba1_exclude", ""), d.get("GFAP_exclude", ""), d["Note"], d.get("Iba1_method", ""),
                                   d.get("Box_size_px", "") if any(d.get("GFAP_AREA_pct_%s" % bk_, "") != "" for bk_ in BOXK) else "",
                                   d.get("Box_size_um", "") if any(d.get("GFAP_AREA_pct_%s" % bk_, "") != "" for bk_ in BOXK) else "",
                                   d.get("Box_area_um2", ""), box_positions(d), d["File"], d["Channels"],
                                   d.get("Left_out_um2", ""), d.get("Analysed_area_um2", "")]):
                cells[(r, c3 + i)] = (v, 0 if st == 6 else 8)
            r += 1
        if len(block) > 1:
            for cc in (0, 2, 3):
                merges.append((start, cc, r - 1, cc))
        keep = [d for d in block if d["Exclude"] != "yes"]   # mean of non-excluded slices
        means = [mean(col) for col in zip(*[numeric_for_mean(d) for d in keep])] if keep else []
        cells[(r, 1)] = ("MEAN (%d slices)" % len(keep), 9)
        for j, v in enumerate(means):
            cells[(r, 4 + j)] = (v, 7)
        per_mouse.append((mid, block[0]["GEN"], block[0]["DRUG"], block[0].get("MOUNTANT", ""), len(keep), len(block) - len(keep), means))
        r += 2
    return dict(name=name, cells=cells, merges=merges, widths=widths), per_mouse


def what_excluded(d):
    """(whole, cd68, iba1, gfap) texts for one image; '' = not excluded."""
    g = d.get("GFAP_exclude", "")
    return ("EXCLUDED" if d.get("Exclude") == "yes" else "",
            "excluded" if d.get("CD68_exclude") == "yes" else "",
            "excluded" if d.get("Iba1_exclude") == "yes" else "",
            "excluded" if g == "yes" else g)


def excluded_sheet(name):
    """One line per image with anything excluded: what, and why (the note)."""
    cells, widths = {}, {}
    head = ["ID", "GEN", "DRUG", "Mounting medium", "SLICE #", "SLICE", "Whole image", "CD68", "Iba1",
            "GFAP", "Note (reason)", "File"]
    for c, h in enumerate(head):
        cells[(0, c)] = (h, 1 if c < 6 else (3 if c < 10 else 1))
    for c, wd in enumerate([10, 6, 8, 16, 8, 28, 13, 10, 10, 16, 70, 50]):
        widths[c] = wd
    ex = [d for d in rows if any(what_excluded(d))]
    ex.sort(key=lambda d: (str(d["ID"]), str(d.get("MOUNTANT", "")),
                           d["SLICE_NO"] if isinstance(d["SLICE_NO"], int) else 0))
    for i, d in enumerate(ex):
        for c, v in enumerate([d["ID"], d["GEN"], d["DRUG"], d.get("MOUNTANT", ""), d["SLICE_NO"], d["SLICE"]]
                              + list(what_excluded(d)) + [d.get("Note", ""), d.get("File", "")]):
            cells[(1 + i, c)] = (v, 8 if (c == 6 and v) else 0)
    if not ex:
        cells[(1, 0)] = ("No excluded slices", 0)
    return dict(name=name, cells=cells, merges=[], widths=widths)


def build_sheets():
    used = set()
    all_sheet, per_mouse = slice_sheet(sheet_name("All slices", used), rows)

    # ---- Per mouse (means of non-excluded slices)
    pm, pmm, pmw = {}, [], {}
    ph = (["ID", "GEN", "DRUG", "Mounting medium", "n slices", "n excluded", "Iba1 (count)", "CD68 area", "CD68 mean",
           "CD68 intden", "CD68 AREA %", "CD68 rawintden", "Iba1+/area", "cell density (per mm^2)",
           "CD68 INTDEN\\Iba1"]
          + ["GFAP %s %s" % (gl, label) for (gl, gk, gf) in GM for (label, rr) in BOXES]
          + ["GFAP %s avg %s" % (sl, n) for (sl, sk) in GS for n in REGIONS]
          + ["Iba1 " + lab for lab in IBA1INT_LABELS])
    n_before_int = len(ph) - len(IBA1INT_LABELS)
    for c, h in enumerate(ph):
        pm[(0, c)] = (h, 1 if c < 6 else (2 if (c < 14 or c >= n_before_int) else (3 if c == 14 else 4)))
        pm[(1, c)] = ("", pm[(0, c)][1])
        pmm.append((0, c, 1, c))
        pmw[c] = 13
    for i, (mid, gen, drug, mnt, nk, nx, means) in enumerate(per_mouse):
        rr = 2 + i
        for c, v in enumerate([mid, gen, drug, mnt, nk, nx]):
            pm[(rr, c)] = (v, 0)
        for j, v in enumerate(means):
            pm[(rr, 6 + j)] = (v, 6)
    sheets = [all_sheet, dict(name=sheet_name("Per mouse", used), cells=pm, merges=pmm, widths=pmw),
              excluded_sheet(sheet_name("Excluded", used))]
    # ---- one tab per mouse (brain), named with its ID
    multi = set(m_ for m_ in [x[0] for x in per_mouse] if [x[0] for x in per_mouse].count(m_) > 1)
    for mid, gen, drug, mnt, nk, nx, means in per_mouse:
        tab = ("%s %s" % (mid, mnt)) if mid in multi else mid    # e.g. '3178 GBI' and '3178 Fluoromount-G'
        sh, _ = slice_sheet(sheet_name(tab, used), [d for d in rows if d["ID"] == mid and d.get("MOUNTANT", "") == mnt])
        sheets.append(sh)
    return sheets


def _save_once():
    f = open(CSV_PATH, "wb")
    w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
    w.writeheader()
    for d in rows:
        w.writerow(dict((k, d.get(k, "")) for k in CSV_FIELDS))
    f.close()
    write_xlsx(XLSX_PATH, build_sheets())


def save_all():
    """Save; if Windows refuses (usually because the Excel file is open in Excel), ask and retry."""
    while True:
        try:
            _save_once()
            return
        except Exception, e_:
            if NO_DIALOGS:
                raise
            gd = GenericDialog("Could not save the results")
            gd.addMessage("The results could not be saved:\n%s\n\n"
                          "Usually this is because 'RESULTS - Iba1 GFAP CD68.xlsx' (or the progress file)\n"
                          "is OPEN in Excel. Close it in Excel, then press OK to try again." % str(e_)[:200])
            gd.setOKLabel("Try again")
            gd.setCancelLabel("Stop")
            gd.showDialog()
            if gd.wasCanceled():
                raise SystemExit


# ================================================================ main loop
files = find_ims(inDir)
IJ.log("Found %d .ims files in %s" % (len(files), inDir))
lastPos = {}
sliceCounter = {}
table = ResultsTable()


def _num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) and "." not in v and "e" not in v.lower() else f
    except Exception:
        return v


def load_old_row(r0):
    """Add one row of an existing progress file to the results."""
    d0 = dict((k, _num(r0.get(k, ""))) for k in CSV_FIELDS)
    parts_ = r0.get("File", "").replace("\\", "/").split("/")
    fold_ = parts_[-2] if len(parts_) > 1 else ""
    fn_ = os.path.splitext(parts_[-1])[0]
    m_ = mountant_for(r0.get("ID", ""), fold_, fn_)
    if m_ and m_ != r0.get("MOUNTANT", ""):
        MNT_FIXED.append(1)
        IJ.log("   mounting medium corrected from the folder name: %s  %s -> %s"
               % (r0.get("File", ""), r0.get("MOUNTANT", ""), m_))
    d0["MOUNTANT"] = m_ or r0.get("MOUNTANT", "")
    om_ = (r0.get("Iba1_method") or "").lower()          # old wording -> the two methods
    d0["Iba1_method"] = "" if not om_ else (AUTO_METHOD if ("auto" in om_ and "cleared" not in om_)
                                            else (HAND_METHOD if "hand" in om_ else r0.get("Iba1_method", "")))
    for k in ("ID", "GEN", "DRUG", "SLICE", "File", "Exclude", "Note", "Channels",
              "Box_size_px", "Box_size_um"):
        d0[k] = r0.get(k, "")
    rows.append(d0)
    done_files.add(r0.get("File", ""))
    sn = d0["SLICE_NO"] if isinstance(d0["SLICE_NO"], int) else 0
    sliceCounter[d0["ID"]] = max(sliceCounter.get(d0["ID"], 0), sn)


done_files = set()
OLD_METHOD = {}          # Iba1 method of images measured before (for points saved without a method file)
for pth_ in sorted(glob.glob(os.path.join(outDir, "old results backup *", os.path.basename(CSV_PATH)))) + [CSV_PATH]:
    if os.path.exists(pth_):            # oldest first, so the newest result wins
        try:
            f = open(pth_, "rb")
            for r0 in csv.DictReader(f):
                if r0.get("Iba1_method", ""):
                    OLD_METHOD[r0.get("File", "").replace("\\", "/")] = r0.get("Iba1_method", "")
            f.close()
        except Exception:
            pass
MNT_FIXED = []
if os.path.exists(CSV_PATH):
    if CONTINUE:
        f = open(CSV_PATH, "rb")
        old_rows = list(csv.DictReader(f))
        f.close()
        OPTIONAL = ("MOUNTANT", "CD68_exclude", "Iba1_exclude", "GFAP_exclude", "Box_area_um2", "Iba1_method", "Iba1_suggested", "Iba1_added", "Iba1_removed",
                    "Left_out_um2", "Analysed_area_um2", "Thr_Iba1") + tuple(IBA1INT_KEYS)
        missing = [k for k in CSV_FIELDS if old_rows and k not in old_rows[0] and k not in OPTIONAL]
        if missing:
            IJ.error("Cannot continue",
                     "The existing results were made with different box/region settings\n"
                     "(e.g. %s).\nUse the same settings as before, or choose 'Start from the beginning'."
                     % ", ".join(missing[:3]))
            raise SystemExit
        for r0 in old_rows:
            load_old_row(r0)
        changed = []
        if rows:
            last = rows[-1]
            for k, v in (("Thr_CD68", thrCD68), ("Thr_GFAP", thrGFAP), ("Rolling", rollingRadius),
                         ("Box_size_px", "%dx%d" % (boxW_px, boxH_px))):
                if str(last.get(k, "")) != str(v):
                    changed.append("%s: before %s, now %s" % (k, last.get(k, ""), v))
            for label, r in BOXES:  # boxes start where you left them
                k = label.replace(" ", "_")
                try:
                    lastPos[label] = (float(last["Box_%s_centre_x" % k]), float(last["Box_%s_centre_y" % k]),
                                      float(last["Box_%s_angle_deg" % k]))
                except Exception:
                    pass
        if changed:
            IJ.log("WARNING - settings differ from images already measured: " + "; ".join(changed))
            if not NO_DIALOGS:
                gd = GenericDialog("Settings changed")
                gd.addMessage("These settings differ from the images already measured:\n\n" +
                              "\n".join(changed) + "\n\nAll images in one dataset should use the same settings.\n"
                              "Click OK to continue anyway, or Cancel to stop.")
                gd.showDialog()
                if gd.wasCanceled():
                    raise SystemExit
        IJ.log("Existing results loaded: %d images already measured." % len(done_files))
        if MNT_FIXED:
            save_all()          # rewrite the Excel with the corrected mounting medium (mice split by mountant)
    else:
        f = open(CSV_PATH, "rb")
        n_old = len(list(csv.DictReader(f)))
        f.close()
        if n_old and not NO_DIALOGS:
            gd = GenericDialog("Start from the beginning?")
            gd.addMessage("You chose 'Start from the beginning', but %d images are already measured.\n\n"
                          "Starting again moves those results into a backup folder and the new\n"
                          "Excel starts empty. (Fiji remembers the last choice in the start window,\n"
                          "so check it each time.)\n\n"
                          "Do you really want to start again from image 1?" % n_old)
            gd.enableYesNoCancel("Yes - start again from image 1", "No - continue where I stopped")
            gd.showDialog()
            if gd.wasCanceled():
                raise SystemExit
            if not gd.wasOKed():
                CONTINUE = True
    if CONTINUE and not GOTO and str(startMode).lower().startswith("start"):
        f = open(CSV_PATH, "rb")
        for r0 in csv.DictReader(f):
            load_old_row(r0)
        f.close()
        IJ.log("Continuing instead of starting again: %d images already measured." % len(done_files))
    elif not CONTINUE:
        # keep the old results as a backup, never delete them
        bdir = os.path.join(outDir, "old results backup " + STAMP)
        for pth in (XLSX_PATH, CSV_PATH):
            if os.path.exists(pth):
                if not os.path.isdir(bdir):
                    os.makedirs(bdir)
                dst_ = os.path.join(bdir, os.path.basename(pth))
                try:
                    os.rename(pth, dst_)
                except Exception:          # e.g. the Excel file is open in Excel: copy it instead
                    import shutil
                    shutil.copy2(pth, dst_)
                    try:
                        os.remove(pth)
                    except Exception:
                        pass
        IJ.log("Starting from the beginning. Previous results moved to: " + bdir)

# ---------- results moved to a backup by 'Start from the beginning' can be brought back
if CONTINUE and not REVIEW and not EDITMICE:
    found_ = []
    for bd_ in sorted(glob.glob(os.path.join(outDir, "old results backup *")), reverse=True):
        bc_ = os.path.join(bd_, os.path.basename(CSV_PATH))
        if os.path.exists(bc_):
            try:
                f = open(bc_, "rb")
                extra_ = [r0 for r0 in csv.DictReader(f) if r0.get("File", "") not in done_files]
                f.close()
            except Exception:
                extra_ = []
            if extra_:
                found_.append((bd_, extra_))
    if found_:
        if NO_DIALOGS:
            take_ = [os.environ.get("CD68GFAP_TEST_RESTORE") == "1"] * len(found_)
        else:
            gd = GenericDialog("Bring back earlier results?")
            gd.addMessage("These backup folders (made by 'Start from the beginning') hold images\n"
                          "that are NOT in the current results. Tick the ones to bring back\n"
                          "(leave unticked if you are re-doing those images) -\n"
                          "only images missing now are added; nothing you measured is replaced.")
            for bd_, extra_ in found_[:6]:
                gd.addCheckbox("%s  (%d images)" % (os.path.basename(bd_), len(extra_)), False)
            gd.showDialog()
            take_ = [gd.getNextBoolean() for x in found_[:6]] if not gd.wasCanceled() else []
        added_ = 0
        for (bd_, extra_), t_ in zip(found_[:6], take_):
            if t_:
                for r0 in extra_:
                    if r0.get("File", "") not in done_files:
                        load_old_row(r0)
                        added_ += 1
        if added_:
            IJ.log("Brought back %d images from the backup folder(s)." % added_)
            save_all()

NAME_COUNT = {}
for f_ in files:
    k_ = (mouse_id(os.path.basename(os.path.dirname(f_))), os.path.splitext(os.path.basename(f_))[0].lower())
    NAME_COUNT[k_] = NAME_COUNT.get(k_, 0) + 1
NAME_MNT_COUNT = {}      # same name AND same mounting medium (for the check-picture folders)
for f_ in files:
    fo_, fn_ = os.path.basename(os.path.dirname(f_)), os.path.splitext(os.path.basename(f_))[0]
    k_ = (mouse_id(fo_), fn_.lower(), guess_mountant(fn_) or guess_mountant(fo_))
    NAME_MNT_COUNT[k_] = NAME_MNT_COUNT.get(k_, 0) + 1

# slice number = position of the image inside its mouse folder (stable, whatever order you measure in)
SLICE_INDEX, _seen = {}, {}
for f_ in files:
    r_ = os.path.relpath(f_, inDir)
    k_ = os.path.dirname(r_)
    _seen[k_] = _seen.get(k_, 0) + 1
    SLICE_INDEX[r_] = _seen[k_]

GOBACK_DONE = []
STEPBACK_DONE = []


def previous_measured(i):
    """Index of the closest earlier image that has a saved result (or None)."""
    have = set(r_.get("File") for r_ in rows)
    for j in range(i - 1, -1, -1):
        if os.path.relpath(files[j], inDir) in have:
            return j
    return None


# ---------- "Review one channel": go through all measured images for ONE channel
REDO_SET = set()


def row_tag(d):
    return "%s_%s_%s_%s" % (d["ID"], d["GEN"], d["DRUG"], d.get("MOUNTANT", ""))


def row_names(d):
    """File names used for this image's points, left-out areas and check pictures."""
    rel = d["File"]
    folder = os.path.basename(os.path.dirname(rel.replace("\\", "/"))) or "unknown"
    fname = os.path.splitext(os.path.basename(rel.replace("\\", "/")))[0]
    mid = d["ID"]
    tag = row_tag(d)
    ambiguous = NAME_COUNT.get((mid, fname.lower()), 0) > 1
    uname = ("%s - %s" % (folder, fname)) if ambiguous else fname
    sn = d["SLICE_NO"] if isinstance(d["SLICE_NO"], int) else 0
    clash = NAME_MNT_COUNT.get((mid, fname.lower(), guess_mountant(fname) or guess_mountant(folder)), 0) > 1
    sub = os.path.join(QC_DIR, tag.replace("_", " "))

    def qc(kind):
        return os.path.join(sub, "%02d  %s - %s.png" % (sn, uname if clash else fname, kind))
    return dict(folder=folder, fname=fname, tag=tag, uname=uname, ambiguous=ambiguous, qc=qc, sub=sub,
                pts=os.path.join(PTS_DIR, "%s__%s__Iba1.roi" % (tag, uname)),
                leftout=_leftout_path(tag, mid, uname))


def _leftout_path(tag, mid, uname):
    p_ = os.path.join(LEFTOUT_DIR, "%s__%s__left_out.roi" % (tag, uname))
    if not os.path.exists(p_):
        other = glob.glob(os.path.join(LEFTOUT_DIR, "%s_*__%s__left_out.roi" % (mid, uname)))
        if other:
            return other[0]
    return p_


def _add_note(d, txt_):
    d["Note"] = (d["Note"] + "; " if d["Note"] else "") + txt_


def _whole_choice(d, ch_flag):
    if d.get("Exclude") == "yes":
        return 2
    return 1 if d.get(ch_flag) == "yes" else 0


def _apply_choice(d, ch, flag, chan, reason, note, old):
    """Set the exclusion flags of one channel from the review answer."""
    why = why_text(reason, note)
    if ch == old and not why:
        return
    if ch == 0:
        if old == 2:
            d["Exclude"] = ""
        d[flag] = ""
        _add_note(d, "%s review: kept%s" % (chan, (" - " + why) if why else ""))
    elif ch == 1:
        d[flag] = "yes"
        if old == 2:
            d["Exclude"] = ""
        _add_note(d, "%s review: %s excluded%s" % (chan, chan, (" - " + why) if why else ""))
    else:
        d["Exclude"] = "yes"
        _add_note(d, "%s review: whole image excluded%s" % (chan, (" - " + why) if why else ""))


def _missing_values(d):
    """True if a channel is now used but was never measured (e.g. it was skipped before)."""
    if d.get("Exclude") == "yes":
        return False
    rel = d["File"]
    chans_ = d.get("Channels", "")
    if doCD68 and "Red" in chans_ and d.get("CD68_AREA_pct", "") == "":
        return True
    if doIba1 and "Far Red" in chans_ and d.get("Iba1_exclude") != "yes" and d.get("Iba1", "") == "":
        return True
    if doGFAP and "Green" in chans_ and d.get("GFAP_exclude") != "yes":
        excl = d.get("GFAP_exclude", "")
        for k, (label, r) in zip(BOXK, BOXES):
            if REGIONS[r] not in excl and d.get("GFAP_AREA_pct_%s" % k, "") == "":
                return True
    return False


def review_channel():
    order = sorted(rows, key=lambda d: (str(d["ID"]), str(d.get("MOUNTANT", "")),
                                        d["SLICE_NO"] if isinstance(d["SLICE_NO"], int) else 0))
    groups = []
    for d in order:
        g = "%s %s %s %s" % (d["ID"], d["GEN"], d["DRUG"], d.get("MOUNTANT", ""))
        if g not in groups:
            groups.append(g)
    if NO_DIALOGS:
        chan, first_group = os.environ.get("CD68GFAP_TEST_REVIEW", "CD68"), 0
        if os.environ.get("CD68GFAP_TEST_REVIEW_ONLYEX"):          # automated test only
            order = [d for d in order if any(what_excluded(d))]
    else:
        gd = GenericDialog("Review one channel")
        gd.addMessage("%d measured images. You go through them one by one for ONE channel:\n"
                      "keep / exclude, add a note, or mark the image to re-measure.\n"
                      "Changes are saved straight away. Cancel = save and stop." % len(order))
        gd.addRadioButtonGroup("Channel", ["CD68", "Iba1", "GFAP", "All channels"], 1, 4, "CD68")
        gd.addMessage("All channels = for each image: CD68, then Iba1, then GFAP.")
        n_ex = len([d for d in order if any(what_excluded(d))])
        gd.addRadioButtonGroup("Images", ["All measured images",
                                          "Only EXCLUDED images (%d - anything excluded)" % n_ex], 2, 1,
                               "All measured images")
        gd.addChoice("Start at mouse", ["(first mouse)"] + groups, "(first mouse)")
        gd.showDialog()
        if gd.wasCanceled():
            raise SystemExit
        chan = gd.getNextRadioButton()
        only_ex = gd.getNextRadioButton().startswith("Only")
        first_group = max(0, gd.getNextChoiceIndex() - 1)
        if only_ex:
            order = [d for d in order if any(what_excluded(d))]
            groups = [g for g in groups if any("%s %s %s %s" % (d["ID"], d["GEN"], d["DRUG"], d.get("MOUNTANT", ""))
                                               == g for d in order)] or groups
            first_group = min(first_group, len(groups) - 1)
            if not order:
                IJ.showMessage("Review", "No excluded images.")
                raise SystemExit
    start = ([i for i, d in enumerate(order)
              if "%s %s %s %s" % (d["ID"], d["GEN"], d["DRUG"], d.get("MOUNTANT", "")) == groups[first_group]]
             or [0])[0] if groups else 0
    IJ.log("Reviewing %s, %d images" % (chan, len(order) - start))
    chan_list = [c_ for c_, on_ in (("CD68", doCD68), ("Iba1", doIba1), ("GFAP", doGFAP)) if on_] \
        if chan.startswith("All") else [chan]
    if NO_DIALOGS and os.environ.get("CD68GFAP_TEST_REVIEW") == "All":     # automated test only
        chan_list = [c_ for c_, on_ in (("CD68", doCD68), ("Iba1", doIba1), ("GFAP", doGFAP)) if on_]
    items = [(d, c) for d in order[start:] for c in chan_list]       # one step = one image + one channel
    n_img = len(order)
    i = start = 0
    step_dir = 1
    while 0 <= i < len(items):
        d, chan = items[i]
        img_no = order.index(d) + 1
        nm = row_names(d)
        rel = d["File"]
        path = os.path.join(inDir, rel.replace("\\", os.sep).replace("/", os.sep))
        top = "%s  %s %s  %s  slice %s (%s)" % (d["ID"], d["GEN"], d["DRUG"], d.get("MOUNTANT", ""),
                                               d["SLICE_NO"], d["SLICE"])
        head = "Image %d of %d  -  %s\n" % (img_no, n_img, top)
        if d.get("Exclude") == "yes":
            head += "This image is currently EXCLUDED as a whole.\n"
        if d.get("Note"):
            head += "Note so far: %s\n" % d["Note"][:150]
        nav = 1
        wins = []
        try:
            if chan == "CD68" or chan == "GFAP":
                key = "Red" if chan == "CD68" else "Green"
                if key not in d.get("Channels", "") or not os.path.exists(path):
                    IJ.log("   %s: no %s channel / file not found" % (rel, chan))
                    i += step_dir if i + step_dir >= 0 else 1      # skip, in the direction you were going
                    continue
                chans, names = open_channels(path)
                wins += chans.values()
                W, H = chans[key].getWidth(), chans[key].getHeight()
                if chan == "CD68":
                    # ----- original image + leave-out areas; CD68 is re-measured live
                    LOr = {"roi": RoiDecoder.open(nm["leftout"]) if os.path.exists(nm["leftout"]) else None,
                           "m": None, "changed": False}
                    cdr = subtract_background(chans["Red"])
                    wins.append(cdr)
                    raw = multi_view("%s  CD68 ORIGINAL" % top, [(chans["Red"], "CD68 raw", Color.white)])
                    ContrastEnhancer().stretchHistogram(raw, 0.35)
                    raw.updateAndDraw()
                    wins.append(raw)
                    qcimp = multi_view("%s  CD68 result (magenta=CD68, green=Iba1, blue=DAPI)" % top,
                                       [(cdr, "CD68 bg-sub", Color.magenta), (chans.get("Far Red"), "Iba1", Color.green),
                                        (chans.get("Blue"), "DAPI", Color.blue)])
                    wins.append(qcimp)

                    def cd68_refresh(first=False):
                        keep = kept_roi(W, H, LOr["roi"])
                        LOr["m"] = measure(cdr, thrCD68, keep)
                        ovq = Overlay()
                        sel = threshold_outline(cdr, thrCD68, keep)
                        if sel is not None:
                            sel.setStrokeColor(Color.yellow)
                            ovq.add(sel)
                        add_leftout(ovq, LOr["roi"])
                        add_label(ovq, "%s   CD68 %.3f %% area (thr %d; yellow = above threshold%s)"
                                  % (top, LOr["m"]["PctArea"], thrCD68,
                                     "; red = left out" if LOr["roi"] is not None else ""), 10, 10)
                        qcimp.setOverlay(ovq)
                        ovr = Overlay()
                        add_leftout(ovr, LOr["roi"])
                        raw.setOverlay(ovr if LOr["roi"] is not None else None)
                        if not first:
                            LOr["changed"] = True

                    def cd68_text():
                        t = "CD68 now: %.3f %% area, mean %.1f" % (LOr["m"]["PctArea"], LOr["m"]["Mean"])
                        if LOr["roi"] is not None:
                            t += "   (left out: %.0f um2)" % roi_area_um2(chans["Red"], LOr["roi"])
                        return t + " " * 20

                    cd68_refresh(first=True)
                    show(raw)
                    if not NO_DIALOGS:
                        IJ.setTool("freehand")
                    if NO_DIALOGS and os.environ.get("CD68GFAP_TEST_REVIEW_LEFTOUT") == rel:   # automated test only
                        LOr["roi"] = Roi(0, 0, W // 2, H)
                        cd68_refresh()
                    choices, flag = CD68_CHOICES, "CD68_exclude"
                else:
                    qcimp = IJ.openImage(nm["qc"]("GFAP")) if os.path.exists(nm["qc"]("GFAP")) else None
                    if qcimp is None:
                        qcimp = multi_view("%s  GFAP" % top, [(chans["Green"], "GFAP", Color.green),
                                                            (chans.get("Blue"), "DAPI", Color.blue)])
                    qcimp.setTitle("%s  GFAP (boxes + magenta outlines)" % top)
                    wins.append(qcimp)
                    show(qcimp)
                    vals = "  ".join("%s: %s%%" % (lab, _fmt(d.get("GFAP_AREA_pct_avg_%s" % rk)))
                                     for lab, rk in zip(REGIONS, REGK))
                    if d.get("GFAP_exclude", "") not in ("", "yes"):
                        vals += "   (excluded: %s)" % d["GFAP_exclude"]
                    choices, flag = GFAP_CHOICES, "GFAP_exclude"
                old = _whole_choice(d, flag)
                move = False
                if NO_DIALOGS:
                    ch = 1 if os.environ.get("CD68GFAP_TEST_REVIEW_EXCL") == rel else old
                    reason, note = QUICK_NOTES[0], ""
                    regs = [rn for rn in REGIONS if rn in d.get("GFAP_exclude", "") and d.get("GFAP_exclude") != "yes"]
                    if chan == "GFAP" and os.environ.get("CD68GFAP_TEST_REVIEW_REG") == rel:
                        regs = [REGIONS[1]]
                    if chan == "GFAP" and os.environ.get("CD68GFAP_TEST_REVIEW_UNREG") == rel:
                        regs = []
                    move = chan == "GFAP" and os.environ.get("CD68GFAP_TEST_REVIEW_MOVE") == rel
                else:
                    gd = NonBlockingGenericDialog("Review %s - image %d of %d" % (chan, img_no, n_img))
                    if chan == "CD68":
                        gd.addMessage(head)
                        gd.addMessage(cd68_text(), Font("SansSerif", Font.BOLD, 13))
                        lbl_ = gd.getMessage()

                        def _refresh_and_label():
                            cd68_refresh()
                            lbl_.setText(cd68_text())
                            lbl_.getParent().validate()
                        gd.addMessage("LEAVE OUT AN AREA: draw around it on the CD68 image, then press\n"
                                      "'Leave out the area I drew'. CD68 is re-measured straight away\n"
                                      "(only CD68 - the rest of the image is not re-done). Iba1 cells inside\n"
                                      "the area are taken off the count.")
                        gd.addButton("Leave out the area I drew", _LeaveOut(raw, LOr, _refresh_and_label, True))
                        gd.addButton("Clear all left-out areas", _LeaveOut(raw, LOr, _refresh_and_label, False))
                        gd.addButton("Show CD68 outlines (what was counted, yellow)", _ShowWindow(qcimp))
                    else:
                        gd.addMessage(head + "\n" + vals)
                    gd.addRadioButtonGroup(chan + " in this image", choices, 3, 1, choices[old])
                    if chan == "GFAP":
                        gd.addMessage("Or exclude ONE region only (keep 'Looks fine' above):")
                        for rn in REGIONS:
                            gd.addCheckbox("Exclude %s only" % rn, rn in d.get("GFAP_exclude", "")
                                           and d.get("GFAP_exclude") != "yes")
                        gd.addCheckbox("MOVE THE BOXES and re-measure GFAP (only GFAP is re-done)", False)
                    gd.addChoice("Reason / note", QUICK_NOTES, QUICK_NOTES[0])
                    gd.addStringField("Note", "", 35)
                    if i > start:
                        gd.enableYesNoCancel("Next  >", "<  Back")
                    else:
                        gd.setOKLabel("Next  >")
                    gd.setCancelLabel("Save and stop")
                    gd.showDialog()
                    if gd.wasCanceled():
                        break
                    ch = choices.index(gd.getNextRadioButton())
                    regs = [rn for rn in REGIONS if gd.getNextBoolean()] if chan == "GFAP" else []
                    move = gd.getNextBoolean() if chan == "GFAP" else False
                    reason, note = gd.getNextChoice(), gd.getNextString().strip()
                    if i > start and not gd.wasOKed():
                        nav = -1
                _apply_choice(d, ch, flag, chan, reason, note, old)

                if chan == "CD68" and LOr["changed"]:
                    # ----- CD68 re-measured with the new left-out areas; Iba1 count/density follow
                    m, roi_lo = LOr["m"], LOr["roi"]
                    old_pct = d.get("CD68_AREA_pct", "")
                    d.update(CD68_area=m["Area"], CD68_mean=m["Mean"], CD68_intden=m["IntDen"],
                             CD68_AREA_pct=m["PctArea"], CD68_rawintden=m["RawIntDen"])
                    if roi_lo is not None:
                        RoiEncoder.save(roi_lo, nm["leftout"])
                    elif os.path.exists(nm["leftout"]):
                        os.remove(nm["leftout"])
                    cal_ = chans["Red"].getCalibration()
                    field = d.get("Field_area_um2", "") or W * cal_.pixelWidth * H * cal_.pixelHeight
                    lo_um2 = roi_area_um2(chans["Red"], roi_lo) if roi_lo is not None else 0.0
                    d["Left_out_um2"] = round(lo_um2, 1) if roi_lo is not None else ""
                    d["Analysed_area_um2"] = round(float(field) - lo_um2, 1)
                    _add_note(d, "CD68 review: left-out area now %.0f um2, CD68 %s -> %.3f %%"
                              % (lo_um2, _fmt(old_pct), m["PctArea"]))
                    if os.path.exists(nm["pts"]) and d.get("Iba1", "") != "":
                        p_all = RoiDecoder.open(nm["pts"])
                        p_in = points_outside(p_all, roi_lo)
                        newc = p_in.size() if p_in is not None else 0
                        if newc != d["Iba1"]:
                            _add_note(d, "Iba1 %s -> %s (cells in left-out area removed)" % (d["Iba1"], newc))
                            d["Iba1"] = newc
                            if p_in is not None:
                                save_points(p_in, nm["pts"], read_method(nm["pts"], d.get("Iba1_method", "")))
                    if doIba1Int and "Far Red" in chans:      # Iba1 intensity follows the left-out areas
                        d.update(iba1_intensity(chans["Far Red"], roi_lo))
                    if d.get("Iba1", "") != "":
                        area = float(d["Analysed_area_um2"])
                        d["Iba1_per_um2"] = d["Iba1"] / area
                        d["Iba1_per_mm2"] = d["Iba1"] / (area / 1e6)
                        d["CD68_INTDEN_per_Iba1"] = (m["IntDen"] / float(d["Iba1"])) if d["Iba1"] > 0 else ""
                    if not os.path.isdir(nm["sub"]):
                        os.makedirs(nm["sub"])
                    IJ.saveAs(qcimp.flatten(), "PNG", nm["qc"]("CD68"))

                if chan == "GFAP" and ch == 0:
                    old_regs = [rn for rn in REGIONS if rn in d.get("GFAP_exclude", "") and d["GFAP_exclude"] != "yes"]
                    if regs != old_regs:
                        d["GFAP_exclude"] = (" + ".join(regs) + " only") if regs else ""
                        for k, (label, r) in zip(BOXK, BOXES):
                            if REGIONS[r] in regs:
                                for (gl, gk, gf) in GM:
                                    d["GFAP_%s_%s" % (gk, k)] = ""
                        for (sl, sk) in GS:
                            for ri, rk in enumerate(REGK):
                                if REGIONS[ri] in regs:
                                    d["GFAP_%s_avg_%s" % (sk, rk)] = ""
                        _add_note(d, "GFAP review: excluded regions now: %s" % (", ".join(regs) or "none"))
                    active = [bi for bi, (lab_, r_) in enumerate(BOXES) if REGIONS[r_] not in regs]
                    missing = [bi for bi in active if d.get("GFAP_AREA_pct_%s" % BOXK[bi], "") == ""]
                    if missing and not move:
                        IJ.log("   %s: GFAP boxes without values - place them now" % rel)
                    if move or missing:
                        # ----- place the boxes again (starting where they were) and re-measure GFAP only
                        if nav != -1:
                            g_raw, dapi = chans["Green"], chans.get("Blue")
                            view = multi_view("%s  move GFAP boxes (green=GFAP, blue=DAPI)" % top,
                                              [(g_raw, "GFAP", Color.green), (dapi, "DAPI", Color.blue)])
                            wins.append(view)
                            show(view)
                            pos = []
                            for bi in active:            # start where the boxes were
                                label, r = BOXES[bi]
                                k = BOXK[bi]
                                try:
                                    pos.append((float(d["Box_%s_centre_x" % k]), float(d["Box_%s_centre_y" % k]),
                                                float(d["Box_%s_angle_deg" % k])))
                                except Exception:
                                    pos.append(lastPos.get(label) or
                                               (((bi % boxesPerRegion) + 1) * W / float(boxesPerRegion + 1),
                                                (1 + 2 * r) * H / 4.0, float(boxAngle)))
                            j = 0
                            while j < len(active):
                                label, r = BOXES[active[j]]
                                pov = Overlay()
                                for bj, gj in zip(active[:j], pos[:j]):
                                    pov.add(box_roi(gj[0], gj[1], gj[2], REGION_COLORS[BOXES[bj][1]]))
                                pos[j], bnav = place_box(view, pos[j], label, REGION_COLORS[r], pov,
                                                         ("<  Back to box " + BOXES[active[j - 1]][0]) if j > 0 else None)
                                if bnav == 0:
                                    raise SystemExit
                                j += -1 if bnav == -1 else 1
                            geoms = pos
                            view.deleteRoi()
                            g = subtract_background(g_raw)
                            wins.append(g)
                            placed = [box_roi(*gg_) for gg_ in geoms]
                            results = [measure(g, thrGFAP, b) for b in placed]
                            for bi, geom, res in zip(active, geoms, results):
                                k = BOXK[bi]
                                for (gl, gk, gf) in GM:
                                    d["GFAP_%s_%s" % (gk, k)] = res[gf]
                                d["Box_%s_centre_x" % k] = round(geom[0], 1)
                                d["Box_%s_centre_y" % k] = round(geom[1], 1)
                                d["Box_%s_angle_deg" % k] = round(geom[2], 1)
                                lastPos[BOXES[bi][0]] = geom
                            for (sl, sk) in GS:
                                gf = [x[2] for x in GM if x[1] == sk][0]
                                for ri, rk in enumerate(REGK):
                                    vv = [res[gf] for bi, res in zip(active, results) if BOXES[bi][1] == ri]
                                    d["GFAP_%s_avg_%s" % (sk, rk)] = mean(vv) if vv else ""
                            gq = multi_view("%s  GFAP result" % top, [(g, "GFAP bg-sub", Color.green),
                                                                     (dapi, "DAPI", Color.blue)])
                            ovg = Overlay()
                            for bi, b, geom, res in zip(active, placed, geoms, results):
                                label, r = BOXES[bi]
                                sel = threshold_outline(g, thrGFAP, b)
                                if sel is not None:
                                    sel.setStrokeColor(Color.magenta)
                                    ovg.add(sel)
                                ovg.add(box_roi(geom[0], geom[1], geom[2], REGION_COLORS[r]))
                                bb = b.getBounds()
                                add_label(ovg, "%s: %.2f%%" % (label, res["PctArea"]), bb.x, bb.y - 20, 14,
                                          REGION_COLORS[r])
                            add_label(ovg, "%s   GFAP thr %d (magenta = above threshold)%s" % (top, thrGFAP,
                                      "".join("   %s EXCLUDED" % rn for rn in regs)), 10, 10)
                            gq.setOverlay(ovg)
                            if not os.path.isdir(nm["sub"]):
                                os.makedirs(nm["sub"])
                            IJ.saveAs(gq.flatten(), "PNG", nm["qc"]("GFAP"))
                            close(gq)
                            _add_note(d, "GFAP review: boxes placed again, GFAP re-measured")

            else:     # ---------- Iba1: your saved points, editable
                if "Far Red" not in d.get("Channels", "") or not os.path.exists(path):
                    IJ.log("   %s: no Iba1 channel / file not found" % rel)
                    i += step_dir if i + step_dir >= 0 else 1
                    continue
                chans, names = open_channels(path)
                wins += chans.values()
                leftout = RoiDecoder.open(nm["leftout"]) if os.path.exists(nm["leftout"]) else None
                old = _whole_choice(d, "Iba1_exclude")
                if NO_DIALOGS:
                    os.environ["CD68GFAP_CURRENT"] = rel      # automated test only
                old_glob = glob.glob(os.path.join(PTS_DIR, "%s_*__%s__Iba1.roi" % (d["ID"], nm["uname"])))
                count, pts, info = count_iba1(chans["Far Red"], chans.get("Blue"), nm["pts"], old_glob,
                                              "%s  Iba1 review (%d of %d)" % (top, img_no, n_img),
                                              remembered=dict(choice=old, reason=QUICK_NOTES[0], note=""),
                                              back_label=("<  Back" if i > start else None),
                                              leftout=leftout, prior_method=d.get("Iba1_method", ""))
                if NO_DIALOGS and os.environ.get("CD68GFAP_TEST_REVIEW_EXCL") == rel:
                    info["choice"] = 1
                nav = info["nav"]
                _apply_choice(d, info["choice"], "Iba1_exclude", "Iba1", info["reason"], info["note"], old)
                if info["choice"] == 0 and count is not None:
                    old_count = d.get("Iba1", "")
                    area = d.get("Analysed_area_um2", "") or d.get("Field_area_um2", "")
                    d["Iba1"] = count
                    d["Iba1_method"] = info["method"]
                    if area != "":
                        d["Iba1_per_um2"] = count / float(area)
                        d["Iba1_per_mm2"] = count / (float(area) / 1e6)
                    d["CD68_INTDEN_per_Iba1"] = (d["CD68_intden"] / float(count)) \
                        if (d.get("CD68_intden", "") != "" and count > 0) else ""
                    if old_count != count:
                        _add_note(d, "Iba1 review: count %s -> %s" % (old_count, count))
                    if pts is not None:
                        qc = multi_view("Iba1", [(chans["Far Red"], "Iba1", Color.yellow),
                                                 (chans.get("Blue"), "DAPI", Color.blue)])
                        ovq = Overlay()
                        add_leftout(ovq, leftout)
                        p2 = pts.clone()
                        p2.setStrokeColor(Color.red)
                        ovq.add(p2)
                        add_label(ovq, "%s   Iba1 cells: %s" % (top, count), 10, 10)
                        qc.setOverlay(ovq)
                        if not os.path.isdir(nm["sub"]):
                            os.makedirs(nm["sub"])
                        IJ.saveAs(qc.flatten(), "PNG", nm["qc"]("Iba1"))
                        close(qc)
        finally:
            for w in wins:
                close(w)
        if _missing_values(d):
            REDO_SET.add(rel)
            IJ.log("   %s: now included but some values were never measured - marked to re-measure" % rel)
        save_all()
        step_dir = nav
        i += nav
    return chan


def _fmt(v):
    try:
        return "%.3f" % float(v)
    except Exception:
        return "-"


# ---------- images measured before Iba1 intensity existed: fill it in (automatic, no clicks)
if doIba1Int and CONTINUE and rows and not EDITMICE:
    todo_int = [d for d in rows if "Far Red" in str(d.get("Channels", ""))
                and (d.get("Iba1int_thr_intden", "") == "" or str(d.get("Thr_Iba1", "")) != str(thrIba1))]
    if todo_int:
        go_int = True
        if not NO_DIALOGS:
            gd = GenericDialog("Iba1 intensity for images already measured")
            gd.addMessage("%d image(s) you measured before do not have the Iba1 intensity yet\n"
                          "(or were measured with a different Iba1 threshold).\n\n"
                          "Measure it for them now? This is automatic (no clicks): each image is\n"
                          "opened, background-subtracted and measured, using your left-out areas.\n"
                          "Nothing else in their results changes." % len(todo_int))
            gd.setOKLabel("Yes - measure them now")
            gd.setCancelLabel("Not now")
            gd.showDialog()
            go_int = gd.wasOKed()
        if go_int:
            for k_, d in enumerate(todo_int):
                IJ.showProgress(k_, len(todo_int))
                IJ.showStatus("Iba1 intensity %d / %d" % (k_ + 1, len(todo_int)))
                path_ = os.path.join(inDir, d["File"].replace("\\", os.sep).replace("/", os.sep))
                if not os.path.exists(path_):
                    IJ.log("   Iba1 intensity: file not found: " + d["File"])
                    continue
                ch_, nm_ = open_channels(path_)
                lo_path = row_names(d)["leftout"]
                lo_ = RoiDecoder.open(lo_path) if os.path.exists(lo_path) else None
                if "Far Red" in ch_:
                    d.update(iba1_intensity(ch_["Far Red"], lo_))
                for c_ in ch_.values():
                    close(c_)
                if k_ % 10 == 9:
                    save_all()
            IJ.showProgress(1.0)
            save_all()
            IJ.log("Iba1 intensity added to %d images measured before." % len(todo_int))

# ---------- "Edit mouse details": change genotype / drug / mounting medium after the fact
if EDITMICE:
    folders_ = []
    for f_ in files:
        fo_ = os.path.basename(os.path.dirname(f_))
        if fo_ not in folders_:
            folders_.append(fo_)
    n_changed = 0
    while folders_:
        labels_ = []
        for fo_ in folders_:
            mid_ = mouse_id(fo_)
            g_, dr_ = MICE.get(mid_, ("?", "?", ""))[:2]
            mn_ = mountant_for(mid_, fo_, "")
            labels_.append("%s   [%s %s  %s]%s" % (fo_, g_ or "?", dr_ or "?", mn_ or "?",
                                                    "  (set by you)" if fo_ in FOLDER_MNT else ""))
        gd = GenericDialog("Edit mouse details")
        gd.addMessage("Choose a mouse folder to change, then press 'Edit'.\n"
                      "Genotype and drug are per mouse; the mounting medium is per folder\n"
                      "(so a mouse can have a GBI folder and a fluro folder).\n"
                      "Measured results are updated straight away - nothing is re-measured.")
        gd.addChoice("Mouse folder", labels_, labels_[0])
        gd.setOKLabel("Edit")
        gd.setCancelLabel("Finished")
        gd.showDialog()
        if gd.wasCanceled():
            break
        fo_ = folders_[gd.getNextChoiceIndex()]
        mid_ = mouse_id(fo_)
        g0, d0_, m0 = MICE.get(mid_, ("", "", ""))
        m0 = mountant_for(mid_, fo_, "") or m0
        ge = GenericDialog("Mouse " + mid_)
        ge.addMessage("Mouse %s   (folder: %s)" % (mid_, fo_))
        ge.addChoice("Genotype (whole mouse)", ["WT", "MUT"], g0 if g0 in ("WT", "MUT") else "WT")
        ge.addChoice("Drug (whole mouse)", ["CNT", "DRUG"], d0_ if d0_ in ("CNT", "DRUG") else "CNT")
        ge.addChoice("Mounting medium (this folder)", MOUNTANTS, m0 if m0 in MOUNTANTS else MOUNTANTS[0])
        ge.addStringField("...or type genotype (optional)", "", 12)
        ge.addStringField("...or type drug (optional)", "", 12)
        ge.addStringField("...or type mounting medium (optional)", "", 12)
        ge.showDialog()
        if ge.wasCanceled():
            continue
        gen_, drug_, mnt_ = ge.getNextChoice(), ge.getNextChoice(), ge.getNextChoice()
        gen_ = ge.getNextString().strip() or gen_
        drug_ = ge.getNextString().strip() or drug_
        mnt_ = ge.getNextString().strip() or mnt_
        MICE[mid_] = (gen_, drug_, MICE.get(mid_, ("", "", ""))[2] or mnt_)
        FOLDER_MNT[fo_] = mnt_
        for d in rows:
            if str(d["ID"]) == mid_:
                d["GEN"], d["DRUG"] = gen_, drug_
            parts_ = d["File"].replace("\\", "/").split("/")
            if len(parts_) > 1 and parts_[-2] == fo_:
                d["MOUNTANT"] = mnt_
                n_changed += 1
        save_mice(MICE)
        save_folder_mnt()
        if rows:
            save_all()
        IJ.log("Mouse %s (%s): %s %s %s" % (mid_, fo_, gen_, drug_, mnt_))
    IJ.log("Mouse details saved. %d measured image(s) in changed folders updated in the Excel." % n_changed)
    raise SystemExit

if REVIEW:
    if not rows:
        msg_ = ("Nothing to review: no measured images were found in this results folder:\n%s\n\n"
                "Check that 'Folder to save results' is the folder with your Excel and the\n"
                "'progress file - used to continue - do not edit.csv'." % outDir)
        IJ.log(msg_)
        if not NO_DIALOGS:
            IJ.showMessage("Review one channel", msg_)
        raise SystemExit
    review_channel()
    todo_ = [os.path.relpath(f_, inDir) for f_ in files if os.path.relpath(f_, inDir) in REDO_SET]
    go_ = False
    if todo_:
        if NO_DIALOGS:
            go_ = True
        else:
            gd = GenericDialog("Re-measure marked images?")
            gd.addMessage("%d image(s) marked to re-measure:\n\n%s\n\n"
                          "Re-measure them now? (Your Iba1 points, boxes and left-out areas are loaded.\n"
                          "Their old results are replaced.)" % (len(todo_), "\n".join(todo_[:20])))
            gd.setOKLabel("Re-measure now")
            gd.setCancelLabel("Not now")
            gd.showDialog()
            go_ = gd.wasOKed()
        if not go_:
            IJ.log("Not re-measured - use 'Go to a specific image' for:\n   " + "\n   ".join(todo_))
    if not go_:
        REDO_SET.clear()
        IJ.log("Review finished. Results saved.")
        raise SystemExit
    IJ.log("Re-measuring %d marked image(s)" % len(todo_))


# ---------- "Go to a specific image"
start_index, only_one, redo_rel = 0, False, None
if GOTO and files:
    rels = [os.path.relpath(f, inDir) for f in files]
    labels = ["%3d.  %s%s" % (i + 1, r_, "   [done]" if r_ in done_files else "") for i, r_ in enumerate(rels)]
    if NO_DIALOGS:
        pick = int(os.environ.get("CD68GFAP_TEST_GOTO", "1")) - 1
        after = os.environ.get("CD68GFAP_TEST_AFTER", "only")
        redo = True
    else:
        first_todo = ([i for i, r_ in enumerate(rels) if r_ not in done_files] or [0])[0]
        gd = GenericDialog("Go to a specific image")
        gd.addMessage("%d images found, %d already measured ([done])." % (len(rels), len(done_files)))
        gd.addChoice("Image", labels, labels[first_todo])
        gd.addRadioButtonGroup("After this image",
                               ["Stop (only this image)", "Continue with the next images (skipping [done])"],
                               2, 1, "Stop (only this image)")
        gd.addCheckbox("If it is [done]: measure it again and REPLACE the old result", True)
        gd.showDialog()
        if gd.wasCanceled():
            raise SystemExit
        pick = gd.getNextChoiceIndex()
        after = "only" if gd.getNextRadioButton().startswith("Stop") else "continue"
        redo = gd.getNextBoolean()
    start_index, only_one = pick, (after == "only")
    if rels[pick] in done_files:
        if redo:
            redo_rel = rels[pick]
        else:
            IJ.log("Image %s is already measured and 'replace' was not ticked - nothing to redo." % rels[pick])
            if only_one:
                start_index = len(files)
    IJ.log("Going to image %d: %s" % (pick + 1, rels[pick]))

n = start_index - 1
again = False            # True = "redo this image" was ticked at the review step
while True:
    if not again:
        n += 1
    redo_now, again = again, False
    if n >= len(files) or (only_one and n > start_index):
        break
    if n < start_index:      # went back past the starting image: carry on from there
        start_index = n
    path = files[n]
    rel = os.path.relpath(path, inDir)
    folder = os.path.basename(os.path.dirname(path)) if os.path.dirname(rel) else "unknown"
    mid = mouse_id(folder)
    fname = os.path.splitext(os.path.basename(path))[0]
    if rel == redo_rel:
        for r_ in [r_ for r_ in rows if r_.get("File") == rel]:   # replace the old result
            rows.remove(r_)
        IJ.log("   re-measuring (old result will be replaced)")
    elif REVIEW and rel in REDO_SET:
        for r_ in [r_ for r_ in rows if r_.get("File") == rel]:   # marked at the review: replace
            rows.remove(r_)
        IJ.log("   re-measuring (marked at the review; old result will be replaced)")
    elif REVIEW:
        continue
    elif rel in done_files and not redo_now:
        continue
    IJ.log("[%d/%d] %s" % (n + 1, len(files), rel))
    IJ.showProgress(n, len(files))

    gen, drug, mnt_mouse = mouse_info(mid, folder)
    mountant = mountant_for(mid, folder, fname)
    tag = "%s_%s_%s_%s" % (mid, gen, drug, mountant)
    # same file name in two folders of one mouse (e.g. gbi + fluro): add the folder to saved file names
    ambiguous = NAME_COUNT.get((mid, fname.lower()), 0) > 1
    uname = ("%s - %s" % (folder, fname)) if ambiguous else fname

    def qc_path(kind):
        """QC_images/<mouse genotype drug mountant>/<slice no> <image> - <channel>.png"""
        sub = os.path.join(QC_DIR, tag.replace("_", " "))
        if not os.path.isdir(sub):
            os.makedirs(sub)
        sn = this_slice_no if isinstance(this_slice_no, int) else 0
        clash = NAME_MNT_COUNT.get((mid, fname.lower(), guess_mountant(fname) or guess_mountant(folder)), 0) > 1
        return os.path.join(sub, "%02d  %s - %s.png" % (sn, uname if clash else fname, kind))
    this_slice_no = SLICE_INDEX.get(rel, "")

    try:
        chans, names = open_channels(path)
    except Exception as e:
        IJ.log("   could not open: %s" % e)
        continue
    cal = chans.values()[0].getCalibration()
    if cal.pixelWidth > 1.0:
        IJ.log("   skipped: pixel size %.2f um (overview, not a 20x field)" % cal.pixelWidth)
        for c in chans.values():
            close(c)
        continue

    any_imp = chans.values()[0]
    field_um2 = any_imp.getWidth() * cal.pixelWidth * any_imp.getHeight() * cal.pixelHeight
    d = dict((k, "") for k in CSV_FIELDS)
    d.update(ID=mid, GEN=gen, DRUG=drug, MOUNTANT=mountant, SLICE_NO=this_slice_no, SLICE=fname, File=rel,
             Channels=" | ".join(names), Field_area_um2=field_um2, Exclude="no",
             Box_size_px="%dx%d" % (boxW_px, boxH_px),
             Box_size_um="%.1fx%.1f" % (boxW_px * cal.pixelWidth, boxH_px * cal.pixelHeight),
             Box_area_um2=round(boxW_px * cal.pixelWidth * boxH_px * cal.pixelHeight, 1) if (doGFAP and "Green" in chans) else "",
             Rolling=rollingRadius, Thr_CD68=thrCD68, Thr_GFAP=thrGFAP)
    windows = []
    label_top = "%s  %s %s  %s  slice %s (%s)" % (mid, gen, drug, mountant, this_slice_no, fname)
    has_cd68 = doCD68 and "Red" in chans
    has_iba1 = doIba1 and "Far Red" in chans
    has_gfap = doGFAP and "Green" in chans

    # ---------- areas left out of CD68 + Iba1 (drawn at the CD68 check; kept for redo / go back)
    W0, H0 = any_imp.getWidth(), any_imp.getHeight()
    leftout_path = os.path.join(LEFTOUT_DIR, "%s__%s__left_out.roi" % (tag, uname))
    LO = {"roi": None, "m": None}
    lo_found = leftout_path if os.path.exists(leftout_path) else \
        (glob.glob(os.path.join(LEFTOUT_DIR, "%s_*__%s__left_out.roi" % (mid, uname))) or [None])[0]
    if lo_found:        # also found when genotype/drug/mounting medium were changed since
        try:
            LO["roi"] = RoiDecoder.open(lo_found)
        except Exception:
            pass
    if NO_DIALOGS and os.environ.get("CD68GFAP_TEST_LEFTOUT") == rel:     # automated test only
        LO["roi"] = Roi(0, 0, W0 // 2, H0)

    # ---------- CD68 measurement (re-done when you leave out an area)
    cd68_qc, cd = None, None
    if has_cd68:
        cd = subtract_background(chans["Red"])
        cd68_qc = multi_view("%s  CD68 result (magenta=CD68, green=Iba1, blue=DAPI)" % label_top,
                             [(cd, "CD68 bg-sub", Color.magenta), (chans.get("Far Red"), "Iba1", Color.green),
                              (chans.get("Blue"), "DAPI", Color.blue)])

    def update_cd68():
        if cd is None:
            return
        keep = kept_roi(W0, H0, LO["roi"])
        m = measure(cd, thrCD68, keep)
        ov = Overlay()
        sel = threshold_outline(cd, thrCD68, keep)
        if sel is not None:
            sel.setStrokeColor(Color.yellow)
            ov.add(sel)
        add_leftout(ov, LO["roi"])
        add_label(ov, "%s   CD68 %.3f %% area (thr %d; yellow = above threshold%s)"
                  % (label_top, m["PctArea"], thrCD68, "; red = left out" if LO["roi"] is not None else ""), 10, 10)
        cd68_qc.setOverlay(ov)
        LO["m"] = m

    update_cd68()

    # ---------- the steps; "< Back" moves to the previous step, answers are remembered
    # step 0 = CD68 check, 1 = Iba1 count + check, 2 = GFAP check + boxes, 3 = review
    S = {"cd68": None, "iba1": None, "gfap": None, "review": None}
    STEP_NAMES = {0: "CD68 check", 1: "Iba1 step", 2: "GFAP step"}
    step, nav_image = 0, None          # nav_image: "redo" / "back_image" / "cancel"

    def whole_excluded_before(k):
        """True if an earlier step excluded the whole image (later steps are skipped)."""
        return any(S[name] is not None and S[name].get("choice") == 2
                   for i_, name in enumerate(("cd68", "iba1", "gfap")) if i_ < k)

    def step_active(k):
        if k == 0:
            return has_cd68 and showRawCD68 and not NO_DIALOGS
        if k == 1:
            return has_iba1 and not whole_excluded_before(1)
        if k == 2:
            return has_gfap and not whole_excluded_before(2)
        return True

    def previous_active(k):
        for j in range(k - 1, -1, -1):
            if step_active(j):
                return j
        return None

    def back_label_for(k):
        j = previous_active(k)
        return ("<  Back to " + STEP_NAMES[j]) if j is not None else None

    gfap_qc = None
    while step <= 3:
        if not step_active(step):
            step += 1
            continue

        # ===== step 0: CD68 check (original image, auto contrast)
        if step == 0:
            mem = S["cd68"] or {}
            raw = multi_view("%s  CD68 ORIGINAL - check for artifacts" % label_top,
                             [(chans["Red"], "CD68 raw", Color.white)])
            ContrastEnhancer().stretchHistogram(raw, 0.35)
            raw.updateAndDraw()
            show(raw)
            IJ.setTool("freehand")

            def cd68_line():
                m = LO["m"]
                t = "CD68: %.3f %% area, mean %.1f" % (m["PctArea"], m["Mean"])
                if LO["roi"] is not None:
                    t += "   (left out: %.0f um2)" % roi_area_um2(any_imp, LO["roi"])
                return t + " " * 20

            def raw_overlay():
                ov_ = Overlay()
                add_leftout(ov_, LO["roi"])
                raw.setOverlay(ov_ if LO["roi"] is not None else None)

            raw_overlay()
            cg = NonBlockingGenericDialog("CD68 check - image %d of %d" % (n + 1, len(files)))
            cg.addMessage("%s\n\n"
                          "Look for bubbles, folds, tears, debris, out-of-focus areas, and bright\n"
                          "specks/streaks that are not CD68 puncta (autofluorescence).\n"
                          "Contrast: Image > Adjust > Brightness/Contrast." % label_top)
            cg.addMessage(cd68_line())
            res_lbl = cg.getMessage()

            def refresh():
                update_cd68()
                raw_overlay()
                res_lbl.setText(cd68_line())
                res_lbl.getParent().validate()

            cg.addMessage("LEAVE OUT AN AREA (e.g. a bubble or fold, but keep the rest of the image):\n"
                          "draw around it on the CD68 image (freehand / polygon / rectangle tool),\n"
                          "then press 'Leave out the area I drew'. Repeat for more areas.\n"
                          "Left-out areas (red) are not measured for CD68, and Iba1 cells in them\n"
                          "are not counted; Iba1 density uses the remaining area.")
            cg.addButton("Leave out the area I drew", _LeaveOut(raw, LO, refresh, True))
            cg.addButton("Clear all left-out areas", _LeaveOut(raw, LO, refresh, False))
            cg.addButton("Show CD68 outlines (what was counted, yellow)", _ShowWindow(cd68_qc))
            cg.addRadioButtonGroup("CD68 in this image", CD68_CHOICES, 3, 1, CD68_CHOICES[mem.get("choice", 0)])
            cg.addChoice("Reason (if excluded)", QUICK_NOTES, mem.get("reason", QUICK_NOTES[0]))
            cg.addStringField("Note", mem.get("note", ""), 35)
            prev_img = previous_measured(n)
            if prev_img is not None:
                cg.enableYesNoCancel("Next  >", "<  Back to previous image")
            cg.showDialog()
            if cg.wasCanceled():
                close(raw)
                raise SystemExit
            ch = CD68_CHOICES.index(cg.getNextRadioButton())
            reason, note = cg.getNextChoice(), cg.getNextString().strip()
            S["cd68"] = dict(choice=ch, reason=reason, note=note)
            if LO["roi"] is not None:
                RoiEncoder.save(LO["roi"], leftout_path)
            elif os.path.exists(leftout_path):
                os.remove(leftout_path)
            for other_ in glob.glob(os.path.join(LEFTOUT_DIR, "%s_*__%s__left_out.roi" % (mid, uname))):
                if os.path.abspath(other_) != os.path.abspath(leftout_path):
                    os.remove(other_)        # older copy saved under another genotype/drug/mountant
            close(raw)
            if cd68_qc.isVisible():
                cd68_qc.hide()
            if prev_img is not None and not cg.wasOKed():
                nav_image = "back_image"
                break
            step += 1
            continue

        # ===== step 1: Iba1 count + check
        if step == 1:
            iba = chans["Far Red"]
            pts_path = os.path.join(PTS_DIR, "%s__%s__Iba1.roi" % (tag, uname))
            # older points (e.g. saved before a genotype fix) - not when the name is shared by 2 folders
            old = glob.glob(os.path.join(PTS_DIR, "%s_*__%s__Iba1.roi" % (mid, uname)))
            os.environ["CD68GFAP_CURRENT"] = rel if NO_DIALOGS else ""
            count, pts, info = count_iba1(iba, chans.get("Blue"), pts_path, old,
                                          "%s  count Iba1 cells" % label_top,
                                          remembered=S["iba1"], back_label=back_label_for(1),
                                          leftout=LO["roi"], prior_method=OLD_METHOD.get(rel.replace("\\", "/"), ""))
            S["iba1"] = dict(choice=info["choice"], reason=info["reason"], note=info["note"],
                             count=count, pts=pts, info=info)
            if info["nav"] == -1:
                step = previous_active(1)
                continue
            step += 1
            continue

        # ===== step 2: GFAP check, boxes, measurement
        if step == 2:
            if gfap_qc is not None:           # coming back: start this step fresh
                windows[:] = [(w_, q_) for (w_, q_) in windows if w_ is not gfap_qc]
                close(gfap_qc)
                gfap_qc = None
            mem = S["gfap"] or {}
            g_raw = chans["Green"]
            dapi = chans.get("Blue")
            W, H = g_raw.getWidth(), g_raw.getHeight()
            view = multi_view("%s  place GFAP boxes (green=GFAP, blue=DAPI)" % label_top,
                              [(g_raw, "GFAP", Color.green), (dapi, "DAPI", Color.blue)])
            show(view)
            gchoice, greason, gnote, went_back, excl_regions = 0, QUICK_NOTES[0], "", False, []
            if not NO_DIALOGS:
                cg = NonBlockingGenericDialog("GFAP check - image %d of %d" % (n + 1, len(files)))
                cg.addMessage("%s\n\nCheck the GFAP image before placing the boxes: bubbles, folds,\n"
                              "tears, debris, out of focus, weak staining, wrong region." % label_top + VIEW_TIP)
                cg.addRadioButtonGroup("GFAP in this image", GFAP_CHOICES, 3, 1, GFAP_CHOICES[mem.get("choice", 0)])
                cg.addChoice("Reason (if excluded)", QUICK_NOTES, mem.get("reason", QUICK_NOTES[0]))
                cg.addStringField("Note", mem.get("note", ""), 35)
                cg.addMessage("Or exclude ONE region only (keep 'Looks fine' ticked above) -\n"
                              "its boxes are skipped and its GFAP values left empty:")
                for rn in REGIONS:
                    cg.addCheckbox("Exclude %s only" % rn, rn in mem.get("excl_regions", []))
                bl = back_label_for(2)
                if bl:
                    cg.enableYesNoCancel("Next  >", bl)
                cg.showDialog()
                if cg.wasCanceled():
                    close(view)
                    raise SystemExit
                gchoice = GFAP_CHOICES.index(cg.getNextRadioButton())
                greason, gnote = cg.getNextChoice(), cg.getNextString().strip()
                excl_regions = [rn for rn in REGIONS if cg.getNextBoolean()]
                went_back = bool(bl) and not cg.wasOKed()
            elif os.environ.get("CD68GFAP_TEST_GFAPEXCL") == rel:   # automated test only
                gchoice = 1
            elif os.environ.get("CD68GFAP_TEST_REGEXCL") == rel:    # automated test only
                excl_regions = [REGIONS[1]]
            if gchoice == 0 and len(excl_regions) == len(REGIONS):
                gchoice = 1                       # all regions excluded = GFAP excluded
            if gchoice != 0:
                excl_regions = []
            S["gfap"] = dict(choice=gchoice, reason=greason, note=gnote, results=None, excl_regions=excl_regions)
            if went_back:
                close(view)
                step = previous_active(2)
                continue
            if gchoice != 0:
                close(view)               # excluded: no boxes, no GFAP values
                step += 1
                continue
            active = [bi for bi, (lab_, r_) in enumerate(BOXES) if REGIONS[r_] not in excl_regions]
            geoms, i, back_to_check = [], 0, False
            while i < len(active):         # one box at a time; "< Back" = previous box
                label, r = BOXES[active[i]]
                if label in lastPos:
                    geom = lastPos[label]
                else:
                    k = active[i] % boxesPerRegion
                    geom = ((k + 1) * W / float(boxesPerRegion + 1), (1 + 2 * r) * H / 4.0, float(boxAngle))
                placedOv = Overlay()
                for bi_, g_ in zip(active[:i], geoms):
                    placedOv.add(box_roi(g_[0], g_[1], g_[2], REGION_COLORS[BOXES[bi_][1]]))
                blab = ("<  Back to box " + BOXES[active[i - 1]][0]) if i > 0 else "<  Back to GFAP check"
                geom, bnav = place_box(view, geom, label, REGION_COLORS[r], placedOv, blab)
                lastPos[label] = geom              # remember where you left it, also when going back
                if bnav == 0:
                    close(view)
                    raise SystemExit
                if bnav == -1:
                    if i == 0:
                        back_to_check = True
                        break
                    i -= 1
                    geoms.pop()
                    continue
                geoms.append(geom)
                i += 1
            if back_to_check:                      # show the GFAP check again (your answers are kept)
                close(view)
                continue
            placed = [box_roi(*g_) for g_ in geoms]
            view.deleteRoi()
            g = subtract_background(g_raw)
            results = [measure(g, thrGFAP, b) for b in placed]
            S["gfap"]["results"] = results
            S["gfap"]["geoms"] = geoms
            S["gfap"]["active"] = active
            gfap_qc = multi_view("%s  GFAP result (green=GFAP, blue=DAPI)" % label_top,
                                 [(g, "GFAP bg-sub", Color.green), (dapi, "DAPI", Color.blue)])
            ov = Overlay()
            for bi_, b, geom, res in zip(active, placed, geoms, results):
                label, r = BOXES[bi_]
                sel = threshold_outline(g, thrGFAP, b)
                if sel is not None:
                    sel.setStrokeColor(Color.magenta)
                    ov.add(sel)
                ov.add(box_roi(geom[0], geom[1], geom[2], REGION_COLORS[r]))
                bb = b.getBounds()
                add_label(ov, "%s: %.2f%%" % (label, res["PctArea"]), bb.x, bb.y - 20, 14, REGION_COLORS[r])
            add_label(ov, "%s   GFAP thr %d (magenta = above threshold)%s" % (label_top, thrGFAP,
                      "".join("   %s EXCLUDED" % rn for rn in excl_regions)), 10, 10)
            gfap_qc.setOverlay(ov)
            close(view)
            show(gfap_qc)
            windows.append((gfap_qc, qc_path("GFAP")))
            close(g)
            step += 1
            continue

        # ===== step 3: review
        if step == 3:
            S["review"] = dict(exclude=False, notes=[], stop=False)
            if NO_DIALOGS:
                if os.environ.get("CD68GFAP_TEST_REDO") == rel and not redo_now:          # automated test only
                    nav_image = "redo"
                elif os.environ.get("CD68GFAP_TEST_GOBACK") == rel and not GOBACK_DONE:   # automated test only
                    GOBACK_DONE.append(1)
                    nav_image = "back_image"
                elif os.environ.get("CD68GFAP_TEST_STEPBACK") == rel and not STEPBACK_DONE:   # automated test only
                    STEPBACK_DONE.append(1)
                    step = previous_active(3)
                    continue
                break
            if not review or whole_excluded_before(3):
                break
            txt = label_top + "\n"
            lo_um2_ = roi_area_um2(any_imp, LO["roi"]) if LO["roi"] is not None else 0.0
            if LO["m"] is not None:
                txt += ("CD68 (above thr %d): %.3f %% area, mean %.1f, intden %.0f\n"
                        % (thrCD68, LO["m"]["PctArea"], LO["m"]["Mean"], LO["m"]["IntDen"]))
            if LO["roi"] is not None:
                txt += "Left out of CD68/Iba1: %.0f um2\n" % lo_um2_
            cnt_ = S["iba1"]["count"] if (S["iba1"] is not None and S["iba1"].get("choice", 0) == 0) else None
            if cnt_ is not None:
                txt += "Iba1 cells: %d   (%.0f per mm2)\n" % (cnt_, cnt_ / ((field_um2 - lo_um2_) / 1e6))
                if LO["m"] is not None and cnt_ > 0:
                    txt += "CD68 intden per Iba1 cell: %.0f\n" % (LO["m"]["IntDen"] / float(cnt_))
            if doIba1Int and "Far Red" in chans:
                if S.get("iba1int") is None or S.get("iba1int_lo") is not LO["roi"]:
                    S["iba1int"], S["iba1int_lo"] = iba1_intensity(chans["Far Red"], LO["roi"]), LO["roi"]
                ii = S["iba1int"]
                txt += ("Iba1 above thr %d: %.2f %% area, mean %.1f, intden %.0f\n"
                        % (thrIba1, ii["Iba1int_AREA_pct"], ii["Iba1int_thr_mean"], ii["Iba1int_thr_intden"]))
            if S["gfap"] is not None and S["gfap"].get("results"):
                for excl_rn in S["gfap"].get("excl_regions", []):
                    txt += "GFAP %s: excluded\n" % excl_rn
                for bi_, res in zip(S["gfap"]["active"], S["gfap"]["results"]):
                    label = BOXES[bi_][0]
                    txt += "GFAP %s: %.2f %% area, mean %.1f\n" % (label, res["PctArea"], res["Mean"])
            gd = NonBlockingGenericDialog("Check image %d of %d" % (n + 1, len(files)))
            gd.addMessage(txt + "\nOutlines = above threshold (GFAP magenta).\n"
                          "Adjust contrast: Image > Adjust > Brightness/Contrast (c slider picks the channel).\n"
                          "The check pictures are saved with the contrast you set.\n"
                          "Hide/show outlines: Image > Overlay > Hide Overlay / Show Overlay.")
            gd.addCheckbox("REDO this image from the start (your points and boxes are kept)", False)
            prev_i = previous_measured(n)
            if prev_i is not None:
                gd.addCheckbox("GO BACK to the previous image (%s) and measure it again -\n"
                               "its old result is replaced; this image is not saved and comes next"
                               % os.path.relpath(files[prev_i], inDir), False)
            gd.addCheckbox("Exclude this image", False)
            gd.addChoice("Quick note", QUICK_NOTES, QUICK_NOTES[0])
            gd.addMessage("Notes for this image (anything you want to remember):")
            gd.addTextAreas("", None, 4, 45)
            gd.addCheckbox("STOP after saving this image (continue later)", False)
            bl = back_label_for(3)
            if bl:
                gd.enableYesNoCancel("Save  -  next image  >", bl)
            else:
                gd.setOKLabel("Save  -  next image  >")
            gd.showDialog()
            if gd.wasCanceled():
                nav_image = "cancel"
                break
            redo = gd.getNextBoolean()
            goback = gd.getNextBoolean() if prev_i is not None else False
            excl = gd.getNextBoolean()
            quick = gd.getNextChoice()
            text = " ".join(gd.getNextText().split())
            stop_after = gd.getNextBoolean()
            if redo:
                nav_image = "redo"
                break
            if goback:
                nav_image = "back_image"
                break
            if bl and not gd.wasOKed():                 # < Back to the previous step
                step = previous_active(3)
                continue
            S["review"] = dict(exclude=excl, stop=stop_after,
                               notes=([quick] if quick != QUICK_NOTES[0] else []) + ([text] if text else []))
            break

    # ---------- leaving this image without saving it
    if nav_image is not None:
        for w, qpath in windows:
            close(w)
        close(cd68_qc)
        close(cd)
        for c in chans.values():
            close(c)
        if nav_image == "cancel":
            break
        if nav_image == "redo":
            IJ.log("   redo requested - measuring this image again")
            again = True
            continue
        if nav_image == "back_image":
            prev_i = previous_measured(n)
            if prev_i is None:
                again = True
                continue
            redo_rel = os.path.relpath(files[prev_i], inDir)
            IJ.log("   going back to " + redo_rel)
            n = prev_i - 1           # the loop adds 1 -> previous image, then continues from there
            continue

    # ---------- put the answers of all steps together into one result row
    def add_note(txt_):
        d["Note"] = (d["Note"] + "; " if d["Note"] else "") + txt_

    cd68_m = LO["m"]
    if LO["roi"] is not None and (has_cd68 or has_iba1):
        lo_um2 = roi_area_um2(any_imp, LO["roi"])
        d["Left_out_um2"] = round(lo_um2, 1)
        d["Analysed_area_um2"] = round(field_um2 - lo_um2, 1)
        add_note("area left out of CD68/Iba1: %.0f um2" % lo_um2)
    else:
        d["Analysed_area_um2"] = round(field_um2, 1)
    analysed_um2 = field_um2 - (d["Left_out_um2"] or 0)
    if has_cd68:
        d.update(CD68_area=cd68_m["Area"], CD68_mean=cd68_m["Mean"], CD68_intden=cd68_m["IntDen"],
                 CD68_AREA_pct=cd68_m["PctArea"], CD68_rawintden=cd68_m["RawIntDen"])
        c = S["cd68"]
        if c is None and NO_DIALOGS and os.environ.get("CD68GFAP_TEST_CD68EXCL") == rel:   # automated test only
            c = dict(choice=1, reason=QUICK_NOTES[0], note="")
        if c is not None:
            why = why_text(c["reason"], c["note"])
            if c["choice"] == 1:
                d["CD68_exclude"] = "yes"
                add_note("CD68 excluded" + (": " + why if why else ""))
            elif c["choice"] == 2:
                d["Exclude"] = "yes"
                add_note("image excluded at CD68 check" + (": " + why if why else ""))
            elif why:
                add_note("CD68: " + why)
        IJ.saveAs(cd68_qc.flatten(), "PNG", qc_path("CD68"))
        close(cd68_qc)
        close(cd)
    elif doCD68:
        add_note("no Red channel")

    if doIba1Int and "Far Red" in chans:
        if S.get("iba1int") is not None and S.get("iba1int_lo") is LO["roi"]:
            d.update(S["iba1int"])                 # already measured for the review window
        else:
            d.update(iba1_intensity(chans["Far Red"], LO["roi"]))

    if has_iba1 and S["iba1"] is not None and step_active(1):
        i1 = S["iba1"]
        info, count, pts = i1["info"], i1["count"], i1["pts"]
        why = why_text(i1["reason"], i1["note"])
        if i1["choice"] == 1:
            d["Iba1_exclude"] = "yes"
            add_note("Iba1 excluded" + (": " + why if why else ""))
        elif i1["choice"] == 2:
            d["Exclude"] = "yes"
            add_note("image excluded at Iba1 check" + (": " + why if why else ""))
        d["Iba1_method"] = info["method"] if i1["choice"] == 0 else ""
        d["Iba1_suggested"] = info["suggested"]
        d["Iba1_added"] = info["added"]
        d["Iba1_removed"] = info["removed"]
        if count is not None and i1["choice"] == 0:
            d["Iba1"] = count
            d["Iba1_per_um2"] = count / analysed_um2
            d["Iba1_per_mm2"] = count / (analysed_um2 / 1e6)
            if d["CD68_intden"] != "" and count > 0:
                d["CD68_INTDEN_per_Iba1"] = d["CD68_intden"] / count
        if pts is not None and i1["choice"] == 0:
            iba = chans["Far Red"]
            qc = multi_view("%s  Iba1" % fname, [(iba, "Iba1", Color.yellow), (chans.get("Blue"), "DAPI", Color.blue)])
            ov = Overlay()
            add_leftout(ov, LO["roi"])
            p2 = pts.clone()
            p2.setStrokeColor(Color.red)
            ov.add(p2)
            add_label(ov, "%s   Iba1 cells: %s" % (label_top, count), 10, 10)
            qc.setOverlay(ov)
            IJ.saveAs(qc.flatten(), "PNG", qc_path("Iba1"))
            close(qc)
    elif doIba1 and "Far Red" not in chans:
        add_note("no Far Red channel")

    if has_gfap and S["gfap"] is not None and step_active(2):
        gg = S["gfap"]
        why = why_text(gg["reason"], gg["note"])
        if gg["choice"] == 1:
            d["GFAP_exclude"] = "yes"
            add_note("GFAP excluded" + (": " + why if why else ""))
        elif gg["choice"] == 2:
            d["Exclude"] = "yes"
            add_note("image excluded at GFAP check" + (": " + why if why else ""))
        if gg.get("excl_regions"):
            d["GFAP_exclude"] = " + ".join(gg["excl_regions"]) + " only"
            add_note("GFAP %s excluded" % " + ".join(gg["excl_regions"]) + (": " + why if why else ""))
        if gg.get("results"):
            results, geoms, active = gg["results"], gg["geoms"], gg["active"]
            for bi_, geom, res in zip(active, geoms, results):
                k = BOXK[bi_]
                for (gl, gk, gf) in GM:
                    d["GFAP_%s_%s" % (gk, k)] = res[gf]
                d["Box_%s_centre_x" % k] = round(geom[0], 1)
                d["Box_%s_centre_y" % k] = round(geom[1], 1)
                d["Box_%s_angle_deg" % k] = round(geom[2], 1)
            for (sl, sk) in GS:
                gf = [x[2] for x in GM if x[1] == sk][0]
                for ri, rk in enumerate(REGK):
                    d["GFAP_%s_avg_%s" % (sk, rk)] = mean([res[gf] for bi_, res in zip(active, results) if BOXES[bi_][1] == ri])
    elif doGFAP and "Green" not in chans:
        add_note("no Green channel")

    stop = False
    if S["review"] is not None:
        if S["review"]["exclude"]:
            d["Exclude"] = "yes"
        for t_ in S["review"]["notes"]:
            add_note(t_)
        stop = S["review"]["stop"]

    rows.append(d)
    REDO_SET.discard(rel)
    save_all()
    table.incrementCounter()
    for k in ["ID", "GEN", "DRUG", "SLICE_NO", "SLICE", "Iba1", "Iba1_per_mm2", "CD68_AREA_pct", "CD68_mean",
             "CD68_intden", "CD68_INTDEN_per_Iba1",
             "Iba1int_AREA_pct", "Iba1int_thr_mean", "Iba1int_thr_intden",
             ] + ["GFAP_AREA_pct_avg_%s" % rk for rk in REGK] + ["Exclude"]:
        v = d[k]
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            table.addValue(k, v)
        else:
            table.addValue(k, str(v))
    if not HEADLESS:
        table.show("Iba1 / GFAP / CD68 results")
    if gfap_qc is not None and not step_active(2):      # GFAP was dropped after going back
        windows[:] = [(w_, q_) for (w_, q_) in windows if w_ is not gfap_qc]
        close(gfap_qc)
    for w, qpath in windows:      # check pictures saved with the contrast you chose
        if qpath:
            IJ.saveAs(w.flatten(), "PNG", qpath)
        close(w)
    for c in chans.values():
        close(c)
    if stop:
        break

IJ.showProgress(1.0)
IJ.log("Done. %d images measured.\nResults (open this): %s\nQC pictures: %s"
       % (len(rows), XLSX_PATH, QC_DIR))
