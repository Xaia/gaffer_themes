##########################################################################
#
#  Copyright (c) 2026, Gaffer Contributors. All rights reserved.
#
#  Redistribution and use in source and binary forms, with or without
#  modification, are permitted provided that the following conditions are
#  met:
#
#      * Redistributions of source code must retain the above
#        copyright notice, this list of conditions and the following
#        disclaimer.
#
#      * Redistributions in binary form must reproduce the above
#        copyright notice, this list of conditions and the following
#        disclaimer in the documentation and/or other materials provided with
#        the distribution.
#
#      * Neither the name of John Haddon nor the names of
#        any other contributors to this software may be used to endorse or
#        promote products derived from this software without specific prior
#        written permission.
#
#  THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS
#  IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
#  THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
#  PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
#  CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
#  EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
#  PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
#  PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
#  LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
#  NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
#  SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#
##########################################################################

import importlib
import os
import pathlib
import string

import imath

import Gaffer
import GafferUI

from . import _StyleSheet

def _rgb( hexColor ) :

	h = hexColor.lstrip( "#" )
	return imath.Color3f(
		int( h[0:2], 16 ) / 255.0,
		int( h[2:4], 16 ) / 255.0,
		int( h[4:6], 16 ) / 255.0,
	)

def _hex( rgb ) :

	return "#{:02x}{:02x}{:02x}".format( rgb[0], rgb[1], rgb[2] )

def _rgba( rgb, alpha ) :

	return "rgba({}, {}, {}, {})".format( rgb[0], rgb[1], rgb[2], alpha )

def _resolve( dottedPath ) :

	parts = dottedPath.split( "." )
	obj = importlib.import_module( parts[0] )
	for attr in parts[1:] :
		obj = getattr( obj, attr )
	return obj

def _graphicsUrlPrefix( probeFile ) :

	candidates = []
	for entry in os.environ.get( "GAFFERUI_IMAGE_PATHS", "" ).split( os.pathsep ) :
		if entry :
			candidates.append( pathlib.Path( entry ) )

	gafferRoot = os.environ.get( "GAFFER_ROOT", "" )
	if gafferRoot :
		candidates.append( pathlib.Path( gafferRoot ) / "graphics" )

	candidates.append( pathlib.Path( __file__ ).resolve().parents[2] / "resources" / "styles" / "graphics" )

	for directory in candidates :
		if ( directory / probeFile ).is_file() :
			return directory.as_posix()

	return ""

def _buildControlIconsQss( prefix, accentTextHex ) :

	gfx = _graphicsUrlPrefix( "{}CheckBoxChecked.png".format( prefix ) )
	if not gfx :
		return ""

	return """
	QLabel#gafferPlugLabel[gafferShowValueChangedIndicator="true"][gafferValueChanged="true"] {{
		background-image: url({gfx}/{p}ValueChanged.png);
		background-repeat: no-repeat;
		background-position: left center;
		color: {fg};
	}}

	QMenu::right-arrow {{
		image: url({gfx}/{p}ArrowRight.png);
		padding: 0px 7px 0px 0px;
	}}

	QCheckBox#gafferCollapsibleToggle::indicator {{
		width: 12px;
		height: 12px;
		background-color: transparent;
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:unchecked {{
		image: url({gfx}/{p}ArrowDown.png);
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:checked {{
		image: url({gfx}/{p}ArrowRight.png);
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:unchecked:hover,
	QCheckBox#gafferCollapsibleToggle::indicator:unchecked:focus {{
		image: url({gfx}/{p}ArrowDownHover.png);
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:checked:hover,
	QCheckBox#gafferCollapsibleToggle::indicator:checked:focus {{
		image: url({gfx}/{p}ArrowRightHover.png);
	}}

	QTreeView::branch:closed:has-children {{
		image: url({gfx}/{p}ArrowRight.png);
	}}
	QTreeView::branch:open:has-children {{
		image: url({gfx}/{p}ArrowDown.png);
	}}

	QCheckBox::indicator {{
		width: 18px;
		height: 18px;
		background-color: transparent;
		border-radius: 3px;
	}}

	QCheckBox::indicator:unchecked {{
		image: url({gfx}/{p}CheckBoxUnchecked.png);
	}}
	QCheckBox::indicator:unchecked:hover,
	QCheckBox::indicator:unchecked:focus,
	QCheckBox[gafferHighlighted="true"]::indicator:unchecked {{
		image: url({gfx}/{p}CheckBoxUncheckedHover.png);
	}}
	QCheckBox::indicator:unchecked:disabled,
	QCheckBox[readOnly="true"]::indicator:unchecked {{
		image: url({gfx}/{p}CheckBoxUncheckedDisabled.png);
	}}

	QCheckBox::indicator:checked {{
		image: url({gfx}/{p}CheckBoxChecked.png);
	}}
	QCheckBox::indicator:checked:hover,
	QCheckBox::indicator:checked:focus,
	QCheckBox[gafferHighlighted="true"]::indicator:checked {{
		image: url({gfx}/{p}CheckBoxCheckedHover.png);
	}}
	QCheckBox::indicator:checked:disabled,
	QCheckBox[readOnly="true"]::indicator:checked {{
		image: url({gfx}/{p}CheckBoxCheckedDisabled.png);
	}}

	QCheckBox::indicator:indeterminate {{
		image: url({gfx}/{p}CheckBoxIndeterminate.png);
	}}
	QCheckBox::indicator:indeterminate:hover,
	QCheckBox::indicator:indeterminate:focus,
	QCheckBox[gafferHighlighted="true"]::indicator:indeterminate {{
		image: url({gfx}/{p}CheckBoxIndeterminateHover.png);
	}}
	QCheckBox::indicator:indeterminate:disabled,
	QCheckBox[readOnly="true"]::indicator:indeterminate {{
		image: url({gfx}/{p}CheckBoxIndeterminateDisabled.png);
	}}

	QCheckBox[gafferDisplayMode="Switch"]::indicator {{
		width: 30px;
		height: 16px;
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked {{
		image: url({gfx}/{p}ToggleOff.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked:hover,
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked:focus,
	QCheckBox[gafferDisplayMode="Switch"][gafferHighlighted="true"]::indicator:unchecked {{
		image: url({gfx}/{p}ToggleOffHover.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked:disabled,
	QCheckBox[gafferDisplayMode="Switch"][readOnly="true"]::indicator:unchecked {{
		image: url({gfx}/{p}ToggleOffDisabled.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked {{
		image: url({gfx}/{p}ToggleOn.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked:hover,
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked:focus,
	QCheckBox[gafferDisplayMode="Switch"][gafferHighlighted="true"]::indicator:checked {{
		image: url({gfx}/{p}ToggleOnHover.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked:disabled,
	QCheckBox[gafferDisplayMode="Switch"][readOnly="true"]::indicator:checked {{
		image: url({gfx}/{p}ToggleOnDisabled.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate {{
		image: url({gfx}/{p}ToggleIndeterminate.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate:hover,
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate:focus,
	QCheckBox[gafferDisplayMode="Switch"][gafferHighlighted="true"]::indicator:indeterminate {{
		image: url({gfx}/{p}ToggleIndeterminateHover.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate:disabled,
	QCheckBox[gafferDisplayMode="Switch"][readOnly="true"]::indicator:indeterminate {{
		image: url({gfx}/{p}ToggleIndeterminateDisabled.png);
	}}

	QTableView::indicator:unchecked {{
		image: url({gfx}/{p}CheckBoxUnchecked.png);
	}}
	QTableView::indicator:unchecked:hover {{
		image: url({gfx}/{p}CheckBoxUncheckedHover.png);
	}}
	QTableView::indicator:checked {{
		image: url({gfx}/{p}CheckBoxChecked.png);
	}}
	QTableView::indicator:checked:hover {{
		image: url({gfx}/{p}CheckBoxCheckedHover.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:unchecked {{
		image: url({gfx}/{p}ToggleOff.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:unchecked:hover {{
		image: url({gfx}/{p}ToggleOffHover.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:checked {{
		image: url({gfx}/{p}ToggleOn.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:checked:hover {{
		image: url({gfx}/{p}ToggleOnHover.png);
	}}
""".format( gfx = gfx, p = prefix, fg = accentTextHex )

_modernChromeTemplate = string.Template(
	"""
	/* ===================================================================== */
	/* Unified modern studio chrome (shared by built-in Dark & Light styles) */
	/* ===================================================================== */

	*[gafferClasses~="GafferUI.Window"] {
		background-color: $gutter;
		border: none;
		color: $fg;
		font-family: "Inter", "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
		font-size: 12px;
	}

	QLabel, QCheckBox, QPushButton, QComboBox, QMenu, QMenuBar,
	QTabBar, QLineEdit, QAbstractItemView, QPlainTextEdit, QDateTimeEdit {
		font-family: "Inter", "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
		font-size: 12px;
		color: $fg;
		selection-background-color: $selectionBg;
		selection-color: $fg;
	}

	QLabel#gafferPlugLabel {
		color: $fgMuted;
	}

	/* Menu bar */

	QMenuBar, #gafferMenuBarWidgetContainer {
		background-color: $menuBar;
		border-bottom: 1px solid $border;
		font-weight: 500;
		min-height: 30px;
		padding: 0px 6px;
	}

	QMenuBar::item {
		background-color: transparent;
		color: $fg;
		padding: 5px 11px;
		border-radius: 3px;
		margin: 3px 1px;
	}

	QMenuBar::item:selected, QMenuBar::item:pressed {
		background-color: $accent;
		color: $accentFg;
	}

	QMenu {
		background-color: $menuBg;
		border: 1px solid $borderStrong;
		border-radius: 5px;
		padding: 5px;
	}

	QMenu::item {
		color: $fg;
		padding: 5px 24px 5px 22px;
		border-radius: 3px;
		margin: 1px 0px;
	}

	QMenu::item:selected {
		background-color: $accent;
		color: $accentFg;
	}

	QMenu::item:disabled {
		color: $fgDisabled;
	}

	QMenu::separator {
		height: 1px;
		background-color: $border;
		margin: 4px 6px;
	}

	QLabel#gafferMenuTitle {
		background-color: $pane;
		color: $fgMuted;
		font-weight: 600;
		padding: 6px 20px;
		border-bottom: 1px solid $border;
		margin-bottom: 4px;
	}

	QLabel#gafferMenuLabeledDivider {
		background-color: transparent;
		color: $fgMuted;
		font-weight: 600;
		font-size: 11px;
		padding: 5px 16px 3px 16px;
	}

	/* Floating rounded panes & tab strips */

	QTabWidget {
		background-color: $tabStrip;
	}

	QTabWidget::pane {
		background-color: $pane;
		top: 0px;
		border: $paneBorder;
		border-bottom-left-radius: 6px;
		border-bottom-right-radius: 6px;
		border-top-right-radius: 6px;
	}

	QTabWidget[gafferHighlighted="true"]::pane {
		border: 1px solid $accent;
		top: 0px;
	}

	QTabBar {
		background-color: $tabStrip;
		font-weight: 500;
	}

	QTabBar::tab {
		color: $fgMuted;
		background-color: transparent;
		border: none;
		border-top: 2px solid transparent;
		border-top-left-radius: 4px;
		border-top-right-radius: 4px;
		padding: 6px 13px;
		margin-top: 3px;
		margin-right: 2px;
		font-weight: 500;
	}

	QTabBar::tab:selected {
		color: $fg;
		background-color: $pane;
		border: none;
		border-top: 2px solid $accent;
		font-weight: 500;
	}

	QTabBar::tab:!selected {
		color: $fgMuted;
		background-color: transparent;
		border: none;
		border-top: 2px solid transparent;
	}

	QTabBar::tab:!selected:hover {
		color: $fg;
		background-color: $rowHover;
	}

	/* Nested subtabs (Node Editor: Parameters | Transform | Visualisation | Node) */

	QTabWidget QTabWidget {
		background-color: transparent;
	}

	QTabWidget QTabWidget::pane {
		background-color: $pane;
		border: none;
		border-top: 1px solid $border;
		border-radius: 0px;
		top: -1px;
	}

	QTabWidget QTabWidget > QTabBar {
		background-color: transparent;
	}

	QTabWidget QTabWidget > QTabBar::tab {
		color: $fgMuted;
		background-color: transparent;
		border: none;
		border-top: none;
		border-bottom: 2px solid transparent;
		border-top-left-radius: 4px;
		border-top-right-radius: 4px;
		padding: 6px 12px;
		margin-top: 4px;
		margin-right: 4px;
	}

	QTabWidget QTabWidget > QTabBar::tab:selected {
		color: $fg;
		background-color: $raised;
		border: none;
		border-top: none;
		border-bottom: 2px solid $accent;
	}

	QTabWidget QTabWidget > QTabBar::tab:!selected {
		color: $fgMuted;
		background-color: transparent;
		border: none;
		border-bottom: 2px solid transparent;
	}

	QTabWidget QTabWidget > QTabBar::tab:!selected:hover {
		color: $fg;
		background-color: $raised;
	}

	/* Splitters */

	QSplitter::handle:vertical {
		height: 4px;
		background-color: $gutter;
		border: none;
		margin: 0px;
		padding: 0px;
	}

	QSplitter::handle:horizontal {
		width: 4px;
		background-color: $gutter;
		border: none;
		margin: 0px;
		padding: 0px;
	}

	QSplitter::handle:hover {
		background-color: $accent;
	}

	/* Collapsible section bars */

	QCheckBox#gafferCollapsibleToggle {
		background-color: $raised;
		color: $fg;
		font-weight: 600;
		font-size: 13px;
		border-radius: 4px;
		padding: 5px 10px;
		margin: 3px 2px 2px 2px;
		min-height: 20px;
	}

	QCheckBox#gafferCollapsibleToggle:checked {
		color: $fgMuted;
		font-weight: 500;
	}

	QCheckBox#gafferCollapsibleToggle:hover {
		background-color: $controlHover;
		color: $fg;
	}

	/* Input fields */

	QLineEdit, QPlainTextEdit {
		background-color: $control;
		color: $fg;
		border: 1px solid $controlBorder;
		border-radius: 3px;
		padding: 2px 7px;
		min-height: 20px;
	}

	QLineEdit[gafferClass="GafferUI.NumericWidget"] {
		font-family: $monospaceFontFamily;
		font-size: 12px;
	}

	QLineEdit[readOnly="true"], QPlainTextEdit[readOnly="true"] {
		background-color: $readOnlyBg;
		color: $fgMuted;
		border: 1px solid $border;
		padding: 2px 7px;
	}

	QLineEdit:focus, QPlainTextEdit[readOnly="false"]:focus, QLineEdit[gafferHighlighted="true"] {
		background-color: $control;
		border: 1px solid $accent;
		padding: 2px 7px;
	}

	QLineEdit[gafferError="true"], QPlainTextEdit[gafferError="true"] {
		background-color: $errorBg;
		border: 1px solid $error;
		color: $errorFg;
	}

	QLineEdit[gafferAnimated="true"] {
		background-color: $animatedBg;
		color: $fg;
		border: 1px solid $borderStrong;
		padding: 2px 7px;
	}

	#gafferSearchField {
		background-color: $control;
		border: 1px solid $controlBorder;
		border-radius: 4px;
		min-height: 24px;
		height: 24px;
		padding-left: 24px;
		padding-right: 8px;
		margin: 4px;
	}

	#gafferSearchField:focus {
		border: 1px solid $accent;
	}

	/* Buttons & dropdowns */

	QPushButton[gafferWithFrame="true"],
	QComboBox,
	QPushButton[gafferWithFrame="true"][gafferThinButton="true"],
	*[gafferPlugValueWidget="true"] QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"] {
		background-color: $control;
		color: $fg;
		border: 1px solid $controlBorder;
		border-radius: 4px;
		padding: 3px 9px;
		margin: 1px;
		font-weight: 500;
		min-height: 18px;
	}

	QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"] {
		padding: 3px 8px;
	}

	QPushButton[gafferWithFrame="true"]:hover,
	QComboBox:hover,
	QPushButton[gafferWithFrame="true"][gafferThinButton="true"]:hover,
	*[gafferPlugValueWidget="true"] QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"]:hover {
		background-color: $controlHover;
		border-color: $borderStrong;
	}

	QPushButton[gafferWithFrame="true"]:focus,
	QComboBox:focus {
		border-color: $accent;
	}

	QPushButton[gafferWithFrame="true"]:pressed {
		background-color: $accent;
		border-color: $accent;
		color: $accentFg;
	}

	QPushButton[gafferWithFrame="true"]:disabled,
	QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"]:disabled,
	QPushButton[gafferWithFrame="true"][gafferUnclickable="true"] {
		background-color: $disabledBg;
		border-color: $border;
		color: $fgDisabled;
	}

	#gafferMenuBarWidgetContainer QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"] {
		background-color: $raised;
		border: 1px solid $border;
		border-radius: 4px;
		padding: 2px 22px 2px 9px;
		min-height: 18px;
		margin: 2px 1px;
	}

	#gafferMenuBarWidgetContainer QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover {
		background-color: $control;
		border-color: $borderStrong;
	}

	*[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"],
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"] {
		background-color: $raised;
		border: 1px solid $controlBorder;
		border-radius: 5px;
		color: $fg;
		padding: 2px 22px 2px 9px;
		min-height: 18px;
	}

	*[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover,
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover {
		background-color: $control;
		border-color: $accent;
	}

	QComboBox {
		padding: 2px 7px;
	}

	QComboBox QAbstractItemView {
		background-color: $control;
		border: 1px solid $borderStrong;
		border-radius: 4px;
		selection-background-color: $accent;
		selection-color: $accentFg;
		padding: 3px;
	}

	/* HierarchyView & TreeViews */

	QTreeView {
		background-color: $pane;
		border: none;
		padding: 0px;
		alternate-background-color: $altRow;
		paint-alternating-row-colors-for-empty-area: 0;
	}

	QTreeView::item {
		padding-top: 2px;
		padding-bottom: 2px;
		border-left: 3px solid transparent;
	}

	*[gafferClass="GafferSceneUI.HierarchyView"] QTreeView::item,
	*[gafferClass="GafferSceneUI.LightEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.RenderPassEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.AttributeEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.SceneInspector"] QTreeView::item,
	*[gafferClass="GafferSceneUI._HistoryWindow"] QTreeView::item,
	*[gafferClass="GafferSceneUI.LightLinkingEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.SetEditor"] QTreeView::item {
		height: 26px;
		padding-top: 0px;
		padding-bottom: 0px;
	}

	QTreeView::item:hover {
		background-color: $rowHover;
	}

	QTreeView::branch:selected,
	QTreeView::branch:selected:active,
	QTreeView::branch:selected:!active {
		background-color: $selectionBg;
	}

	QTreeView::item:selected,
	QTreeView::item:selected:active,
	QTreeView::item:selected:!active {
		background-color: $selectionBg;
		border-left: 3px solid $accent;
		color: $fg;
	}

	QHeaderView::section {
		background-color: $raised;
		color: $fgMuted;
		font-weight: 500;
		font-size: 11px;
		border: none;
		border-bottom: 1px solid $border;
		padding: 5px 8px;
		margin: 0px;
	}

	_TableView {
		background-color: $pane;
		gridline-color: $border;
		border: none;
	}

	_TableView::item:selected, QTableView::item:selected {
		background-color: $selectionBg;
		color: $fg;
	}

	/* Modern slim scrollbars */

	QScrollBar {
		background-color: transparent;
		border: none;
		border-radius: 4px;
	}

	QScrollBar:vertical {
		width: 8px;
		margin: 2px;
	}

	QScrollBar:horizontal {
		height: 8px;
		margin: 2px;
	}

	QScrollBar::add-page, QScrollBar::sub-page {
		background: transparent;
		border: none;
	}

	QScrollBar::add-line, QScrollBar::sub-line {
		width: 0px;
		height: 0px;
		background: transparent;
		border: none;
	}

	QScrollBar::handle {
		background-color: $scrollHandle;
		border-radius: 4px;
		border: none;
	}

	QScrollBar::handle:vertical {
		min-height: 24px;
	}

	QScrollBar::handle:horizontal {
		min-width: 24px;
	}

	QScrollBar::handle:hover {
		background-color: $scrollHandleHover;
	}

	QScrollBar::handle:pressed {
		background-color: $accent;
	}

	/* Tooltips */

	QToolTip {
		background-color: $tooltipBg;
		color: $fg;
		border: 1px solid $borderStrong;
		border-radius: 5px;
		padding: 5px 8px;
	}

	/* Viewer toolbar & floating tool rail */

	*[gafferClass="GafferUI.Viewer"] *[gafferClass="GafferUI.StandardNodeToolbar"],
	*[gafferClass="GafferUI.Viewer"] *[gafferClass="GafferUI.Viewer._Toolbar"] {
		background-color: $toolbarBg;
		border-bottom: 1px solid $border;
	}

	*[gafferClass="GafferUI.Viewer._ToolChooser"] {
		background-color: $toolRailBg;
		border: 1px solid $border;
		border-radius: 7px;
		padding: 3px;
	}

	QCheckBox[gafferDisplayMode="Tool"] {
		background-color: transparent;
		border: 1px solid transparent;
		border-radius: 5px;
		width: 28px;
		height: 28px;
		padding-left: 3px;
	}

	QCheckBox[gafferDisplayMode="Tool"]:checked {
		background-color: $accent;
		border-color: $accent;
	}

	QCheckBox[gafferDisplayMode="Tool"]:hover {
		border-color: $borderStrong;
		border-width: 1px;
		padding-left: 3px;
		background-color: $control;
	}

	QCheckBox[gafferDisplayMode="Tool"]:checked:hover {
		background-color: $accentHover;
		border-color: $accentHover;
	}

	#gafferColorInspector,
	*[gafferClass="GafferSceneUI.TransformToolUI._SelectionWidget"],
	*[gafferClass="GafferSceneUI.CropWindowToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI.TransformToolUI._TargetTipWidget"] > QFrame,
	*[gafferClass="GafferSceneUI.InteractiveRenderUI._ViewRenderControlUI"] > QFrame,
	*[gafferClass="GafferSceneUI.ImageSelectionToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI.PaintToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI._SceneViewInspector"] > QFrame {
		background-color: $overlayBg;
		border: 1px solid $overlayBorder;
		border-radius: 7px;
		padding: 5px 10px;
	}

	/* Breadcrumbs & Pinning */

	QWidget[gafferClass="GafferUI.BreadCrumbsWidget"] {
		background-color: $pane;
		border: 1px solid $borderStrong;
		border-radius: 7px;
		padding: 2px 6px;
	}

	QFrame[gafferClass="GafferUI.CompoundEditor._PinningWidget"] {
		background-color: transparent;
		border-radius: 4px;
	}

	/* Progress bars */

	QProgressBar {
		background-color: $border;
		border: none;
		border-radius: 3px;
		height: 6px;
		padding: 0px;
		text-align: center;
	}

	QProgressBar::chunk:horizontal {
		background-color: $accent;
		border-radius: 3px;
	}

	/* Custom-painted Sliders & Timeline styled purely via Qt properties (zero _StyleSheet coupling) */

	*[gafferClasses~="GafferUI.Slider"] {
		qproperty-gafferTrackColor: $sliderTrack;
		qproperty-gafferFillColor: $sliderFill;
		qproperty-gafferHandleColor: $sliderHandle;
		qproperty-gafferHandleHighlightColor: $accentHover;
		qproperty-gafferHandleBorderColor: $sliderHandleBorder;
		qproperty-gafferTickColor: $sliderTick;
	}

	*[gafferClass="GafferUI.Timeline._TimelineSlider"] {
		qproperty-gafferPlayheadColor: $playhead;
		qproperty-gafferHoverPlayheadColor: $playheadHover;
	}

	/* Timeline bar */

	*[gafferClass="GafferUI.Timeline"] {
		background-color: $gutter;
		border-top: 1px solid $border;
		min-height: 40px;
	}

	*[gafferClass="GafferUI.Timeline"] QLineEdit {
		background-color: $raised;
		border: 1px solid $border;
		border-radius: 3px;
		padding: 1px 1px;
		font-size: 11px;
		min-height: 20px;
	}

	*[gafferClass="GafferUI.Timeline"] QLineEdit:focus {
		background-color: $control;
		border-color: $accent;
	}

	*[gafferClass="GafferUI.Timeline"] QPushButton {
		background-color: $raised;
		border: 1px solid $border;
		border-radius: 3px;
		padding: 3px 6px;
		min-width: 24px;
		min-height: 22px;
	}

	*[gafferClass="GafferUI.Timeline"] QPushButton:hover {
		background-color: $control;
		border-color: $borderStrong;
	}

	/* Node Editor header polish */

	*[gafferClass="GafferUI.NodeEditor"] QLabel[gafferClass="GafferUI.Label"] {
		color: $fgMuted;
		font-size: 11px;
		padding-right: 4px;
	}

	*[gafferClass="GafferUI.NodeEditor"] QLineEdit[gafferClass="GafferUI.NameWidget"] {
		background-color: transparent;
		border: 1px solid transparent;
		font-size: 13px;
		font-weight: 600;
		color: $fg;
		padding: 1px 4px;
	}

	*[gafferClass="GafferUI.NodeEditor"] QLineEdit[gafferClass="GafferUI.NameWidget"]:hover {
		background-color: $raised;
		border-color: $controlBorder;
	}

	*[gafferClass="GafferUI.NodeEditor"] QLineEdit[gafferClass="GafferUI.NameWidget"]:focus {
		background-color: $control;
		border-color: $accent;
	}

	/* Editor & Inspector tab consistency */

	*[gafferClass="GafferUI.AnimationEditor"],
	*[gafferClass="GafferSceneUI.UVInspector"],
	*[gafferClass="GafferImageUI.ImageInspector"],
	*[gafferClass="GafferUI.PythonEditor"],
	*[gafferClass="GafferDispatchUI.LocalJobs"] {
		background-color: $pane;
	}

	*[gafferClass="GafferUI.AnimationEditor"] QWidget,
	*[gafferClass="GafferSceneUI.UVInspector"] QFrame {
		background-color: $pane;
	}

	*[gafferClass="GafferUI.PythonEditor"] QPlainTextEdit {
		background-color: $codeBg;
		color: $fg;
		border: 1px solid $border;
		font-family: $monospaceFontFamily;
		font-size: 12px;
	}

	*[gafferClass="GafferUI.PlugLayout"] {
		background-color: $pane;
	}

	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.PlugLayout"],
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.LayoutPlugValueWidget"] {
		background-color: transparent;
	}
	"""
)

_stringMetadataSnapshot = None
_registeredClassKeys = []

def _snapshotStringMetadata( targets ) :

	global _stringMetadataSnapshot
	if _stringMetadataSnapshot is not None :
		return
	snapshot = []
	for target, key in targets :
		snapshot.append( ( target, key, Gaffer.Metadata.value( target, key ) ) )
	_stringMetadataSnapshot = snapshot

def _restoreMetadata() :

	if _stringMetadataSnapshot is not None :
		for target, key, value in _stringMetadataSnapshot :
			if value is None :
				Gaffer.Metadata.deregisterValue( target, key )
			else :
				Gaffer.Metadata.registerValue( target, key, value )

	for target, key in _registeredClassKeys :
		try :
			Gaffer.Metadata.deregisterValue( target, key )
		except Exception :
			pass
	_registeredClassKeys.clear()

class _ModernStyle( GafferUI.StandardStyle ) :

	_corePalette = None
	_chromeExtras = None
	_glColors = None
	_iconPrefix = "dark"
	_viewportBg = "#191a1d"
	_graphBg = "#1b1c1f"
	_backdropBg = "#232427"
	_noduleColor = "#b2bac7"
	_cropBorder = "#e4e6e9"
	_cropMask = imath.Color4f( 0.0, 0.0, 0.0, 0.45 )
	_lightToolColor = "#dcdcdc"
	_lightToolArc = "#5aa2f0"
	_lightToolDisabled = "#6b6f76"

	def __init__( self ) :

		GafferUI.StandardStyle.__init__( self )
		self.__cachedStyleSheet = None
		self.__configureGLStyle()

	def __configureGLStyle( self ) :

		Color = GafferUI.StandardStyle.Color
		for tokenName, hexValue in self._glColors.items() :
			if hasattr( Color, tokenName ) :
				self.setColor( getattr( Color, tokenName ), _rgb( hexValue ) )

		if hasattr( self, "setNodeHighlightMode" ) :
			self.setNodeHighlightMode( GafferUI.StandardStyle.NodeHighlightMode.Ring )
			self.setNodeRingWidth( 2.0 )
			self.setNodeRingOffset( 4.0 )

		if hasattr( self, "setNodeFocusMode" ) :
			self.setNodeFocusMode( GafferUI.StandardStyle.NodeFocusMode.Badge )

		if hasattr( self, "setBackdropCornerRadius" ) :
			self.setBackdropCornerRadius( 1.0 )

		if hasattr( self, "setGraphGridVisible" ) :
			self.setGraphGridVisible( True )

		if hasattr( self, "setConnectionWidth" ) :
			self.setConnectionWidth( 2.2, 0.5 )
		if hasattr( self, "setAuxiliaryConnectionWidth" ) :
			self.setAuxiliaryConnectionWidth( 0.14 )
		if hasattr( self, "setConnectionDashPattern" ) :
			self.setConnectionDashPattern( 1.4, 1.0 )

	def palette( self ) :

		return dict( self._corePalette )

	def styleSheet( self ) :

		if self.__cachedStyleSheet is None :
			variables = {
				"roundedCornerRadius" : "6px",
				"widgetCornerRadius" : "4px",
				"controlCornerRadius" : "3px",
				"toolOverlayInset" : "44px",
				"font" : "12px",
				"monospaceFontFamily" : '"JetBrains Mono", "Menlo", "SFMono-Regular", "Consolas", "Liberation Mono", monospace',
				"monospaceFontSize" : "12px",
			}

			p = self._corePalette
			chromeVars = {
				"pane" : _hex( p["background"] ),
				"gutter" : _hex( p["surface"] ),
				"control" : _hex( p["control"] ),
				"border" : _hex( p["border"] ),
				"fg" : _hex( p["foreground"] ),
				"fgMuted" : _hex( p["foregroundMuted"] ),
				"accent" : _hex( p["accent"] ),
				"accentFg" : _hex( p["accentForeground"] ),
				"error" : _hex( p["error"] ),
				"animatedBg" : _hex( p["animated"] ),
				"monospaceFontFamily" : variables["monospaceFontFamily"],
			}
			chromeVars.update( self._chromeExtras )

			extra = _modernChromeTemplate.substitute( chromeVars ) + _buildControlIconsQss(
				self._iconPrefix, chromeVars["fg"]
			)
			sheet, _, _ = _StyleSheet._buildStyleSheet(
				palette = self._corePalette,
				variables = variables,
				extraStyleSheet = extra,
			)
			self.__cachedStyleSheet = sheet

		return self.__cachedStyleSheet

	def activate( self, applicationRoot ) :

		# Collect all targets we modify so switching back to Classic live restores stock cleanly.
		deregisterTargets = (
			( "GafferDispatch.TaskNode", "nodeGadget:color" ),
			( "GafferDispatch.TaskNode.TaskPlug", "nodule:color" ),
			( "GafferDispatch.TaskNode.TaskPlug", "connectionGadget:color" ),
			( "Gaffer.SubGraph", "nodeGadget:color" ),
			( "Gaffer.BoxIO", "nodeGadget:color" ),
			( "Gaffer.EditScope", "nodeGadget:color" ),
			( "Gaffer.Random", "nodeGadget:color" ),
			( "Gaffer.RandomChoice", "nodeGadget:color" ),
			( "Gaffer.Expression", "nodeGadget:color" ),
			( "Gaffer.Animation", "nodeGadget:color" ),
			( "Gaffer.Spreadsheet", "nodeGadget:color" ),
			( "GafferScene.ScenePlug", "nodule:color" ),
			( "GafferScene.SceneProcessor", "nodeGadget:color" ),
			( "GafferScene.SceneElementProcessor", "nodeGadget:color" ),
			( "GafferScene.FilterPlug", "nodule:color" ),
			( "GafferScene.Transform", "nodeGadget:color" ),
			( "GafferScene.Constraint", "nodeGadget:color" ),
			( "GafferScene.GlobalsProcessor", "nodeGadget:color" ),
			( "Gaffer.FloatPlug", "nodule:color" ),
			( "Gaffer.Color3fPlug", "nodule:color" ),
			( "Gaffer.V3fPlug", "nodule:color" ),
		)

		nodeAccents = (
			( "GafferScene.SceneNode", "#5a8bc4" ),
			( "GafferScene.Light", "#d49a45" ),
			( "GafferScene.Camera", "#6a9ed4" ),
			( "GafferScene.Shader", "#4da69c" ),
			( "GafferScene.ShaderAssignment", "#4da69c" ),
			( "GafferScene.Filter", "#9474c4" ),
			( "GafferScene.GlobalsProcessor", "#6fa37b" ),
			( "GafferScene.Outputs", "#6fa37b" ),
			( "GafferScene.InteractiveRender", "#c96b6b" ),
			( "GafferDispatch.TaskNode", "#c96b6b" ),
			( "Gaffer.SubGraph", "#7b8494" ),
			( "Gaffer.EditScope", "#6b92c4" ),
			( "GafferImage.ImageNode", "#c48a5a" ),
		)

		noduleShapes = (
			( "GafferScene.ScenePlug", "capsule" ),
			( "GafferImage.ImagePlug", "capsule" ),
			( "GafferScene.FilterPlug", "diamond" ),
			( "GafferDispatch.TaskNode.TaskPlug", "hollowCapsule" ),
			( "Gaffer.Color3fPlug", "ring" ),
		)

		connectionWidths = (
			( "GafferScene.ScenePlug", 1.45 ),
			( "GafferImage.ImagePlug", 1.35 ),
			( "GafferScene.FilterPlug", 0.9 ),
			( "GafferDispatch.TaskNode.TaskPlug", 1.15 ),
			( "Gaffer.FloatPlug", 0.8 ),
			( "Gaffer.IntPlug", 0.8 ),
			( "Gaffer.BoolPlug", 0.8 ),
			( "Gaffer.StringPlug", 0.8 ),
			( "Gaffer.V2fPlug", 0.8 ),
			( "Gaffer.V3fPlug", 0.8 ),
			( "Gaffer.Color3fPlug", 0.8 ),
		)

		p = self._iconPrefix
		nodeGlyphs = (
			( "GafferScene.SceneReader", "{}GlyphSource.png".format( p ) ),
			( "GafferScene.SceneNode", "{}GlyphScene.png".format( p ) ),
			( "GafferScene.Group", "{}GlyphGroup.png".format( p ) ),
			( "GafferScene.Prune", "{}GlyphPrune.png".format( p ) ),
			( "GafferScene.Transform", "{}GlyphTransform.png".format( p ) ),
			( "GafferScene.Constraint", "{}GlyphTransform.png".format( p ) ),
			( "GafferScene.Light", "{}GlyphLight.png".format( p ) ),
			( "GafferScene.Camera", "{}GlyphCamera.png".format( p ) ),
			( "GafferScene.Shader", "{}GlyphShader.png".format( p ) ),
			( "GafferScene.ShaderAssignment", "{}GlyphLook.png".format( p ) ),
			( "GafferScene.Filter", "{}GlyphFilter.png".format( p ) ),
			( "GafferScene.GlobalsProcessor", "{}GlyphGlobals.png".format( p ) ),
			( "GafferScene.Outputs", "{}GlyphOutput.png".format( p ) ),
			( "GafferScene.InteractiveRender", "{}GlyphRender.png".format( p ) ),
			( "GafferDispatch.TaskNode", "{}GlyphTask.png".format( p ) ),
			( "Gaffer.Expression", "{}GlyphExpression.png".format( p ) ),
			( "Gaffer.Random", "{}GlyphExpression.png".format( p ) ),
			( "Gaffer.Animation", "{}GlyphExpression.png".format( p ) ),
			( "Gaffer.Spreadsheet", "{}GlyphSpreadsheet.png".format( p ) ),
			( "Gaffer.SubGraph", "{}GlyphBox.png".format( p ) ),
			( "Gaffer.EditScope", "{}GlyphEditScope.png".format( p ) ),
			( "GafferImage.ImageNode", "{}GlyphImage.png".format( p ) ),
		)

		_snapshotStringMetadata(
			(
				( "graphEditor", "backgroundColor" ),
				( "viewer", "backgroundColor" ),
				( "uvInspector", "backgroundColor" ),
				( "animationEditor", "backgroundColor" ),
				( "cropWindowTool", "borderColor" ),
				( "cropWindowTool", "maskColor" ),
				( "lightTool", "color" ),
				( "lightTool", "arcColor" ),
				( "lightTool", "disabledColor" ),
			)
		)

		def registerClassMeta( target, key, value ) :
			Gaffer.Metadata.registerValue( target, key, value )
			_registeredClassKeys.append( ( target, key ) )

		# 1. Remove stock per-type rainbow body washes in favour of subtle left accent bars
		for targetPath, key in deregisterTargets :
			try :
				Gaffer.Metadata.deregisterValue( _resolve( targetPath ), key )
			except ( ImportError, AttributeError ) :
				pass

		# 2. Compact Houdini-inspired node card proportions & clear two-line typography
		registerClassMeta( Gaffer.Node, "nodeGadget:minWidth", 11.5 )
		registerClassMeta( Gaffer.Node, "nodeGadget:padding", 0.72 )
		# Toggle False -> True so existing StandardNodeGadgets rebuild two-line subtitle colours live
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:typeLabelVisible", False )
		registerClassMeta( Gaffer.Node, "nodeGadget:typeLabelVisible", True )
		registerClassMeta( Gaffer.Backdrop, "nodeGadget:color", _rgb( self._backdropBg ) )
		registerClassMeta( Gaffer.Plug, "nodule:color", _rgb( self._noduleColor ) )

		# Subtle left category accent bars
		for targetPath, hexAccent in nodeAccents :
			try :
				registerClassMeta( _resolve( targetPath ), "nodeGadget:accentColor", _rgb( hexAccent ) )
			except ( ImportError, AttributeError ) :
				pass

		# 3. Port shapes encode plug type
		for targetPath, shape in noduleShapes :
			try :
				registerClassMeta( _resolve( targetPath ), "nodule:shape", shape )
			except ( ImportError, AttributeError ) :
				pass

		# 4. Wire weight by plug type; only task wires are dashed
		for targetPath, width in connectionWidths :
			try :
				registerClassMeta( _resolve( targetPath ), "connectionGadget:width", width )
			except ( ImportError, AttributeError ) :
				pass

		try :
			registerClassMeta( _resolve( "GafferDispatch.TaskNode.TaskPlug" ), "connectionGadget:style", "dashed" )
		except ( ImportError, AttributeError ) :
			pass

		# 5. Cohesive OpenGL viewport backgrounds across all tabs
		Gaffer.Metadata.registerValue( "graphEditor", "backgroundColor", _rgb( self._graphBg ) )
		Gaffer.Metadata.registerValue( "viewer", "backgroundColor", _rgb( self._viewportBg ) )
		Gaffer.Metadata.registerValue( "uvInspector", "backgroundColor", _rgb( self._viewportBg ) )
		Gaffer.Metadata.registerValue( "animationEditor", "backgroundColor", _rgb( self._viewportBg ) )

		# 6. Tool overlay colours
		Gaffer.Metadata.registerValue( "cropWindowTool", "borderColor", _rgb( self._cropBorder ) )
		Gaffer.Metadata.registerValue( "cropWindowTool", "maskColor", self._cropMask )
		Gaffer.Metadata.registerValue( "lightTool", "color", _rgb( self._lightToolColor ) )
		Gaffer.Metadata.registerValue( "lightTool", "arcColor", _rgb( self._lightToolArc ) )
		Gaffer.Metadata.registerValue( "lightTool", "disabledColor", _rgb( self._lightToolDisabled ) )

		# 7. Style-matched monochrome family glyphs
		for targetPath, iconFile in nodeGlyphs :
			try :
				target = _resolve( targetPath )
				registerClassMeta( target, "icon", iconFile )
				registerClassMeta( target, "iconScale", 1.55 )
			except ( ImportError, AttributeError ) :
				pass

		# 8. Install / refresh interactive Graph Editor minimap & zoom badge
		try :
			from . import _GraphOverlay
			_GraphOverlay.install( applicationRoot )
		except Exception :
			pass

	def deactivate( self, applicationRoot ) :

		_restoreMetadata()
		try :
			from . import _GraphOverlay
			_GraphOverlay.uninstall()
		except Exception :
			pass

class DarkStyle( _ModernStyle ) :

	_iconPrefix = "dark"
	_viewportBg = "#191a1d"
	_graphBg = "#1b1c1f"
	_backdropBg = "#232427"
	_noduleColor = "#b2bac7"
	_cropBorder = "#e4e6e9"
	_cropMask = imath.Color4f( 0.0, 0.0, 0.0, 0.45 )
	_lightToolColor = "#dcdcdc"
	_lightToolArc = "#5aa2f0"
	_lightToolDisabled = "#6b6f76"

	_corePalette = {
		"background" : ( 34, 35, 38 ),
		"surface" : ( 23, 24, 26 ),
		"control" : ( 49, 51, 55 ),
		"border" : ( 46, 48, 52 ),
		"foreground" : ( 228, 230, 233 ),
		"foregroundMuted" : ( 162, 166, 173 ),
		"accent" : ( 90, 162, 240 ),
		"accentForeground" : ( 11, 18, 32 ),
		"error" : ( 242, 96, 90 ),
		"warning" : ( 233, 162, 59 ),
		"info" : ( 122, 181, 244 ),
		"animated" : ( 56, 58, 64 ),
	}

	_chromeExtras = {
		"menuBar" : "#111214",
		"menuBg" : "#25262a",
		"tabStrip" : "#1c1d20",
		"raised" : "#292a2e",
		"paneBorder" : "none",
		"borderStrong" : "#4a4d53",
		"controlBorder" : "#3c3f45",
		"controlHover" : "#3e4147",
		"readOnlyBg" : "#2a2b2f",
		"disabledBg" : "#27282c",
		"fgDisabled" : "#6b6f76",
		"selectionBg" : "#24476e",
		"altRow" : "#26272a",
		"rowHover" : "#35373c",
		"scrollHandle" : "#4a4d53",
		"scrollHandleHover" : "#6b6f76",
		"tooltipBg" : "#17181a",
		"toolbarBg" : "#262629",
		"toolRailBg" : "rgba(34, 35, 38, 232)",
		"accentHover" : "#7ab5f4",
		"overlayBg" : "rgba(17, 18, 20, 210)",
		"overlayBorder" : "rgba(255, 255, 255, 20)",
		"errorBg" : "#462c2d",
		"errorFg" : "#ffd9d6",
		"codeBg" : "#1b1c1f",
		"sliderTrack" : "#17181a",
		"sliderFill" : "rgba(90, 162, 240, 217)",
		"sliderHandle" : "#e4e6e9",
		"sliderHandleBorder" : "#222326",
		"sliderTick" : "#8f959e",
		"playhead" : "#e4e6e9",
		"playheadHover" : "#8f959e",
	}

	_glColors = {
		"BackgroundColor" : "#1b1c1f",
		"SunkenColor" : "#17181a",
		"RaisedColor" : "#2c2e34",
		"ForegroundColor" : "#f2f4f8",
		"HighlightColor" : "#5aa2f0",
		"ConnectionColor" : "#757d8a",
		"AuxiliaryConnectionColor" : "#5a606b",
		"AnimationCurveColor" : "#e4e6e9",
		"FocusRegionColor" : "#5aa2f0",
		"DisabledBlendColor" : "#23252a",
		"BypassLineColor" : "#6f7785",
		"BypassLineActiveColor" : "#b8c0ce",
		"BypassLineDynamicColor" : "#e9a23b",
		"XAxisColor" : "#c5625c",
		"YAxisColor" : "#6fa66f",
		"ZAxisColor" : "#5f88c6",
		"NodeBorderColor" : "#4b505a",
	}

class LightStyle( _ModernStyle ) :

	_iconPrefix = "light"
	_viewportBg = "#d4d8df"
	_graphBg = "#dde1e7"
	_backdropBg = "#e8ecf2"
	_noduleColor = "#525a68"
	_cropBorder = "#1c1f24"
	_cropMask = imath.Color4f( 0.0, 0.0, 0.0, 0.25 )
	_lightToolColor = "#2c323c"
	_lightToolArc = "#256fd6"
	_lightToolDisabled = "#8d96a4"

	_corePalette = {
		"background" : ( 243, 245, 248 ),
		"surface" : ( 223, 227, 232 ),
		"control" : ( 255, 255, 255 ),
		"border" : ( 200, 206, 216 ),
		"foreground" : ( 28, 31, 36 ),
		"foregroundMuted" : ( 90, 98, 112 ),
		"accent" : ( 37, 111, 214 ),
		"accentForeground" : ( 255, 255, 255 ),
		"error" : ( 212, 63, 58 ),
		"warning" : ( 196, 122, 20 ),
		"info" : ( 37, 111, 214 ),
		"animated" : ( 220, 235, 212 ),
	}

	_chromeExtras = {
		"menuBar" : "#d5dae1",
		"menuBg" : "#ffffff",
		"tabStrip" : "#e5e8ed",
		"raised" : "#e6e9ef",
		"paneBorder" : "1px solid #d0d5df",
		"borderStrong" : "#adb5c2",
		"controlBorder" : "#c4cbd6",
		"controlHover" : "#eef1f6",
		"readOnlyBg" : "#ebeef3",
		"disabledBg" : "#eaedf2",
		"fgDisabled" : "#98a0ad",
		"selectionBg" : "#d7e6fa",
		"altRow" : "#eceff4",
		"rowHover" : "#e4e8ef",
		"scrollHandle" : "#bcc4d0",
		"scrollHandleHover" : "#99a3b3",
		"tooltipBg" : "#ffffff",
		"toolbarBg" : "#eaedf2",
		"toolRailBg" : "rgba(243, 245, 248, 238)",
		"accentHover" : "#3880e4",
		"overlayBg" : "rgba(243, 245, 248, 232)",
		"overlayBorder" : "rgba(28, 31, 36, 36)",
		"errorBg" : "#fce8e7",
		"errorFg" : "#9e231e",
		"codeBg" : "#ffffff",
		"sliderTrack" : "#cfd5df",
		"sliderFill" : "rgba(37, 111, 214, 224)",
		"sliderHandle" : "#ffffff",
		"sliderHandleBorder" : "#5e6878",
		"sliderTick" : "#646c7a",
		"playhead" : "#256fd6",
		"playheadHover" : "#6e7787",
	}

	_glColors = {
		"BackgroundColor" : "#dde1e7",
		"SunkenColor" : "#cfd5df",
		"RaisedColor" : "#f8f9fb",
		"ForegroundColor" : "#181b20",
		"HighlightColor" : "#256fd6",
		"ConnectionColor" : "#7a8392",
		"AuxiliaryConnectionColor" : "#969fad",
		"AnimationCurveColor" : "#252932",
		"FocusRegionColor" : "#256fd6",
		"DisabledBlendColor" : "#e3e7ee",
		"BypassLineColor" : "#7c8494",
		"BypassLineActiveColor" : "#2f3642",
		"BypassLineDynamicColor" : "#c47a14",
		"XAxisColor" : "#c44b45",
		"YAxisColor" : "#448a48",
		"ZAxisColor" : "#3b6eb8",
		"NodeBorderColor" : "#bcc3cf",
	}
