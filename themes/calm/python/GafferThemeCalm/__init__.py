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

import imath

import Gaffer
import GafferUI

def _rgb( hexColor ) :

	h = hexColor.lstrip( "#" )
	return imath.Color3f(
		int( h[0:2], 16 ) / 255.0,
		int( h[2:4], 16 ) / 255.0,
		int( h[4:6], 16 ) / 255.0,
	)

def _resolve( dottedPath ) :

	parts = dottedPath.split( "." )
	obj = importlib.import_module( parts[0] )
	for attr in parts[1:] :
		obj = getattr( obj, attr )
	return obj

def _graphicsUrlPrefix() :

	candidates = []
	for entry in os.environ.get( "GAFFERUI_IMAGE_PATHS", "" ).split( os.pathsep ) :
		if entry :
			candidates.append( pathlib.Path( entry ) )

	gafferRoot = os.environ.get( "GAFFER_ROOT", "" )
	if gafferRoot :
		candidates.append( pathlib.Path( gafferRoot ) / "graphics" )

	candidates.append( pathlib.Path( __file__ ).resolve().parents[2] / "graphics" )

	for directory in candidates :
		if ( directory / "calmCheckBoxChecked.png" ).is_file() :
			return directory.as_posix()

	return ""

def _buildExtraStyleSheet() :

	gfx = _graphicsUrlPrefix()
	controlIconsQss = ""
	if gfx :
		controlIconsQss = """
	QCheckBox::indicator {{
		width: 20px;
		height: 20px;
		background-color: transparent;
		border-radius: 4px;
	}}

	QCheckBox::indicator:unchecked {{
		image: url({gfx}/calmCheckBoxUnchecked.png);
	}}
	QCheckBox::indicator:unchecked:hover,
	QCheckBox::indicator:unchecked:focus,
	QCheckBox[gafferHighlighted="true"]::indicator:unchecked {{
		image: url({gfx}/calmCheckBoxUncheckedHover.png);
	}}
	QCheckBox::indicator:unchecked:disabled,
	QCheckBox[readOnly="true"]::indicator:unchecked {{
		image: url({gfx}/calmCheckBoxUncheckedDisabled.png);
	}}

	QCheckBox::indicator:checked {{
		image: url({gfx}/calmCheckBoxChecked.png);
	}}
	QCheckBox::indicator:checked:hover,
	QCheckBox::indicator:checked:focus,
	QCheckBox[gafferHighlighted="true"]::indicator:checked {{
		image: url({gfx}/calmCheckBoxCheckedHover.png);
	}}
	QCheckBox::indicator:checked:disabled,
	QCheckBox[readOnly="true"]::indicator:checked {{
		image: url({gfx}/calmCheckBoxCheckedDisabled.png);
	}}

	QCheckBox::indicator:indeterminate {{
		image: url({gfx}/calmCheckBoxIndeterminate.png);
	}}
	QCheckBox::indicator:indeterminate:hover,
	QCheckBox::indicator:indeterminate:focus,
	QCheckBox[gafferHighlighted="true"]::indicator:indeterminate {{
		image: url({gfx}/calmCheckBoxIndeterminateHover.png);
	}}
	QCheckBox::indicator:indeterminate:disabled,
	QCheckBox[readOnly="true"]::indicator:indeterminate {{
		image: url({gfx}/calmCheckBoxIndeterminateDisabled.png);
	}}

	QCheckBox[gafferDisplayMode="Switch"]::indicator {{
		width: 32px;
		height: 20px;
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked {{
		image: url({gfx}/calmToggleOff.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked:hover,
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked:focus,
	QCheckBox[gafferDisplayMode="Switch"][gafferHighlighted="true"]::indicator:unchecked {{
		image: url({gfx}/calmToggleOffHover.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:unchecked:disabled,
	QCheckBox[gafferDisplayMode="Switch"][readOnly="true"]::indicator:unchecked {{
		image: url({gfx}/calmToggleOffDisabled.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked {{
		image: url({gfx}/calmToggleOn.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked:hover,
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked:focus,
	QCheckBox[gafferDisplayMode="Switch"][gafferHighlighted="true"]::indicator:checked {{
		image: url({gfx}/calmToggleOnHover.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:checked:disabled,
	QCheckBox[gafferDisplayMode="Switch"][readOnly="true"]::indicator:checked {{
		image: url({gfx}/calmToggleOnDisabled.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate {{
		image: url({gfx}/calmToggleIndeterminate.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate:hover,
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate:focus,
	QCheckBox[gafferDisplayMode="Switch"][gafferHighlighted="true"]::indicator:indeterminate {{
		image: url({gfx}/calmToggleIndeterminateHover.png);
	}}
	QCheckBox[gafferDisplayMode="Switch"]::indicator:indeterminate:disabled,
	QCheckBox[gafferDisplayMode="Switch"][readOnly="true"]::indicator:indeterminate {{
		image: url({gfx}/calmToggleIndeterminateDisabled.png);
	}}

	QTableView::indicator:unchecked {{
		image: url({gfx}/calmCheckBoxUnchecked.png);
	}}
	QTableView::indicator:unchecked:hover {{
		image: url({gfx}/calmCheckBoxUncheckedHover.png);
	}}
	QTableView::indicator:checked {{
		image: url({gfx}/calmCheckBoxChecked.png);
	}}
	QTableView::indicator:checked:hover {{
		image: url({gfx}/calmCheckBoxCheckedHover.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:unchecked {{
		image: url({gfx}/calmToggleOff.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:unchecked:hover {{
		image: url({gfx}/calmToggleOffHover.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:checked {{
		image: url({gfx}/calmToggleOn.png);
	}}
	QTableView[gafferToggleIndicator="true"]::indicator:checked:hover {{
		image: url({gfx}/calmToggleOnHover.png);
	}}
""".format( gfx = gfx )

	return """
	/* ===================================================================== */
	/* Calm (v3) structural chrome overrides                                 */
	/* ===================================================================== */

	*[gafferClasses~="GafferUI.Window"] {
		background-color: $backgroundDarkest;
		border: 1px solid $borderColor;
		font-family: "Inter", "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
	}

	QLabel, QCheckBox, QPushButton, QComboBox, QMenu, QMenuBar,
	QTabBar, QLineEdit, QAbstractItemView, QPlainTextEdit, QDateTimeEdit {
		font-family: "Inter", "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
		font-size: $font;
		selection-background-color: rgba(90, 162, 240, 96);
		selection-color: $foreground;
	}

	/* Menu bar & top header strip */

	QMenuBar, #gafferMenuBarWidgetContainer {
		background-color: $backgroundDarker;
		border-bottom: 1px solid $borderColor;
		font-weight: 500;
		padding: 1px 4px;
	}

	QMenuBar::item {
		background-color: transparent;
		color: #b7bcc4;
		padding: 5px 9px;
		border-radius: 4px;
		margin: 2px 1px;
	}

	QMenuBar::item:selected, QMenuBar::item:pressed {
		background-color: rgba(255, 255, 255, 18);
		color: $foreground;
	}

	QMenu {
		background-color: #212328;
		border: 1px solid #353841;
		border-radius: 6px;
		padding: 5px 4px;
	}

	QMenu::item {
		color: $foreground;
		padding: 5px 24px 5px 20px;
		border-radius: 4px;
		margin: 1px 3px;
	}

	QMenu::item:selected {
		background-color: rgba(90, 162, 240, 64);
		color: #f3f5f8;
	}

	QMenu::separator {
		height: 1px;
		background-color: #30333b;
		margin: 4px 8px;
	}

	QLabel#gafferMenuTitle {
		background-color: #191b1f;
		color: #9ba1ab;
		font-weight: 600;
		padding: 6px 20px;
		border-bottom: 1px solid #2c2f36;
		margin-bottom: 4px;
	}

	QLabel#gafferMenuLabeledDivider {
		background-color: transparent;
		color: #868c96;
		font-weight: 600;
		padding: 5px 16px 3px 16px;
		margin-top: 2px;
		margin-bottom: 2px;
	}

	/* Modern flat panels & underlined tabs */

	QTabWidget::pane {
		background-color: $background;
		top: -1px;
		border: 1px solid $borderColor;
		border-radius: $roundedCornerRadius;
		border-top-left-radius: 0px;
	}

	QTabWidget QTabWidget::pane {
		background-color: #212328;
		border: 1px solid #2e3138;
		border-radius: $widgetCornerRadius;
		border-top-left-radius: 0px;
	}

	QTabWidget[gafferHighlighted="true"]::pane {
		border: 1px solid $brightColor;
		top: -1px;
	}

	QTabBar {
		background-color: transparent;
		font-weight: 500;
	}

	QTabBar::tab {
		color: #8d939e;
		background-color: transparent;
		border: none;
		border-bottom: 2px solid transparent;
		border-top-left-radius: 5px;
		border-top-right-radius: 5px;
		padding: 5px 11px;
		margin-right: 2px;
		font-weight: 500;
	}

	QTabBar::tab:selected {
		color: $foreground;
		background-color: #24262c;
		border: none;
		border-bottom: 2px solid $brightColor;
		font-weight: 600;
	}

	QTabBar::tab:!selected {
		color: #8d939e;
		background-color: transparent;
		border: none;
		border-bottom: 2px solid transparent;
	}

	QTabBar::tab:!selected:hover {
		color: #cfd3da;
		background-color: rgba(255, 255, 255, 10);
	}

	QTabWidget QTabWidget > QTabBar::tab:selected {
		color: $foreground;
		background-color: #282b32;
		border: none;
		border-bottom: 2px solid $brightColor;
	}

	QTabWidget QTabWidget > QTabBar::tab:!selected {
		color: #8d939e;
		background-color: transparent;
		border: none;
		border-bottom: 2px solid transparent;
	}

	QTabWidget[gafferHighlighted="true"] > QTabBar::tab:selected {
		border: none;
		border-bottom: 2px solid $brightColor;
	}

	QTabWidget[gafferHighlighted="true"] > QTabBar::tab:!selected {
		border-bottom: 2px solid transparent;
	}

	/* Splitters */

	QSplitter::handle:vertical {
		height: 3px;
		background-color: $backgroundDarkest;
		border: none;
		margin: 0px;
		padding: 0px;
	}

	QSplitter::handle:horizontal {
		width: 3px;
		background-color: $backgroundDarkest;
		border: none;
		margin: 0px;
		padding: 0px;
	}

	QSplitter::handle:hover {
		background-color: $brightColor;
	}

	/* Inputs & Search */

	QLineEdit, QPlainTextEdit {
		background-color: #16181c;
		color: $foreground;
		border: 1px solid #30333b;
		border-radius: $controlCornerRadius;
		padding: 3px 6px;
		min-height: 16px;
	}

	QLineEdit[readOnly="true"], QPlainTextEdit[readOnly="true"] {
		background-color: #1c1e23;
		color: #9ba1ab;
		border: 1px solid #282b32;
		padding: 3px 6px;
	}

	QLineEdit:focus, QPlainTextEdit[readOnly="false"]:focus, QLineEdit[gafferHighlighted="true"] {
		background-color: #191c22;
		border: 1px solid $brightColor;
		padding: 3px 6px;
	}

	QLineEdit[gafferError="true"], QPlainTextEdit[gafferError="true"] {
		background-color: rgba(242, 96, 90, 38);
		border: 1px solid $errorColor;
		color: #ffd6d4;
	}

	QLineEdit[gafferAnimated="true"] {
		background-color: $animatedColor;
		border: 1px solid #484c57;
		border-left: 2px solid #8f959e;
		padding: 3px 6px;
	}

	#gafferSearchField {
		background-color: #16181c;
		border: 1px solid #2f323a;
		border-radius: 6px;
		min-height: 22px;
		height: 22px;
		padding-left: 22px;
		padding-right: 8px;
		margin-left: 4px;
		margin-right: 4px;
	}

	#gafferSearchField:focus {
		border: 1px solid $brightColor;
	}

	/* Flat modern buttons & comboboxes (no glossy gradients) */

	QPushButton[gafferWithFrame="true"],
	QComboBox,
	QPushButton[gafferWithFrame="true"][gafferThinButton="true"],
	*[gafferPlugValueWidget="true"] QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"] {
		background-color: #262930;
		color: $foreground;
		border: 1px solid #353942;
		border-radius: $widgetCornerRadius;
		padding: 3px 8px;
		margin: 1px;
		font-weight: 500;
	}

	QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"] {
		padding: 3px 7px;
	}

	QPushButton[gafferWithFrame="true"]:hover,
	QComboBox:hover,
	QPushButton[gafferWithFrame="true"][gafferThinButton="true"]:hover,
	*[gafferPlugValueWidget="true"] QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"]:hover {
		background-color: #2f333c;
		border-color: #484d59;
	}

	QPushButton[gafferWithFrame="true"]:focus,
	QComboBox:focus {
		border-color: $brightColor;
	}

	QPushButton[gafferWithFrame="true"]:pressed {
		background-color: $brightColor;
		border-color: $brightColor;
		color: $brightColorForeground;
	}

	QPushButton[gafferWithFrame="true"]:disabled,
	QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"]:disabled,
	QPushButton[gafferWithFrame="true"][gafferUnclickable="true"] {
		background-color: #1e2025;
		border-color: #2a2d34;
		color: #656a72;
	}

	#gafferMenuBarWidgetContainer QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"] {
		background-color: #252830;
		border: 1px solid #353942;
		border-radius: 5px;
		padding: 2px 22px 2px 8px;
		min-height: 16px;
		margin-top: 2px;
		margin-bottom: 2px;
	}

	#gafferMenuBarWidgetContainer QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover {
		background-color: #2f333d;
		border-color: #484d5a;
	}

	*[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"],
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"] {
		background-color: #1f3248;
		border: 1px solid #34567c;
		border-radius: 5px;
		color: #d8e8fa;
		padding: 2px 22px 2px 8px;
		min-height: 16px;
	}

	*[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover,
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover {
		background-color: #27405d;
		border-color: $brightColor;
	}

	QComboBox {
		padding: 3px 6px;
	}

	QComboBox QAbstractItemView {
		background-color: #212328;
		border: 1px solid #353841;
		border-radius: 5px;
		selection-background-color: rgba(90, 162, 240, 72);
		selection-color: $foreground;
		padding: 3px;
	}

	/* Clean flat TreeViews & Tables (no loud zebra stripes!) */

	QTreeView {
		background-color: #1b1d21;
		border: 1px solid #282b32;
		border-radius: $widgetCornerRadius;
		padding: 2px;
		alternate-background-color: rgba(255, 255, 255, 4);
		paint-alternating-row-colors-for-empty-area: 0;
	}

	QTreeView::item {
		padding-top: 2px;
		padding-bottom: 2px;
		border-radius: 3px;
	}

	*[gafferClass="GafferSceneUI.HierarchyView"] QTreeView::item,
	*[gafferClass="GafferSceneUI.LightEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.RenderPassEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.AttributeEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.SceneInspector"] QTreeView::item,
	*[gafferClass="GafferSceneUI._HistoryWindow"] QTreeView::item,
	*[gafferClass="GafferSceneUI.LightLinkingEditor"] QTreeView::item,
	*[gafferClass="GafferSceneUI.SetEditor"] QTreeView::item {
		height: 23px;
		padding-top: 0px;
		padding-bottom: 0px;
	}

	QTreeView::item:hover {
		background-color: rgba(255, 255, 255, 10);
	}

	QTreeView::item:selected {
		background-color: rgba(90, 162, 240, 72);
		color: #f0f4fa;
	}

	QHeaderView::section {
		background-color: #1d1f24;
		color: #8b919c;
		font-weight: 600;
		border: none;
		border-bottom: 1px solid #2c2f36;
		padding: 4px 6px;
		margin: 0px;
	}

	_TableView {
		background-color: #1b1d21;
		gridline-color: #282b32;
		border: 1px solid #282b32;
		border-radius: $widgetCornerRadius;
	}

	_TableView::item:selected, QTableView::item:selected {
		background-color: rgba(90, 162, 240, 72);
		color: #f0f4fa;
	}

	/* Collapsible sections */

	QCheckBox#gafferCollapsibleToggle {
		color: #d6d9df;
		font-weight: 600;
		padding: 3px 0px;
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
		background-color: rgba(255, 255, 255, 28);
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
		background-color: rgba(255, 255, 255, 58);
	}

	QScrollBar::handle:pressed {
		background-color: $brightColor;
	}

	/* Dark glass tooltips */

	QToolTip {
		background-color: #181a1f;
		color: $foreground;
		border: 1px solid #353942;
		border-radius: 5px;
		padding: 5px 8px;
	}

	/* Viewer tool rail & frosted glass HUD overlays */

	QCheckBox[gafferDisplayMode="Tool"] {
		background-color: rgba(24, 26, 30, 224);
		border: 1px solid #31343d;
		border-radius: 6px;
		width: 30px;
		height: 30px;
		padding-left: 4px;
	}

	QCheckBox[gafferDisplayMode="Tool"]:checked {
		background-color: $brightColor;
		border-color: $brightColor;
	}

	QCheckBox[gafferDisplayMode="Tool"]:hover {
		border-color: $brightColor;
		border-width: 1px;
		padding-left: 4px;
		background-color: rgba(45, 49, 58, 236);
	}

	QCheckBox[gafferDisplayMode="Tool"]:checked:hover {
		background-color: #6eb0f4;
		border-color: #6eb0f4;
	}

	#gafferColorInspector,
	*[gafferClass="GafferSceneUI.TransformToolUI._SelectionWidget"],
	*[gafferClass="GafferSceneUI.CropWindowToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI.TransformToolUI._TargetTipWidget"] > QFrame,
	*[gafferClass="GafferSceneUI.InteractiveRenderUI._ViewRenderControlUI"] > QFrame,
	*[gafferClass="GafferSceneUI.ImageSelectionToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI.PaintToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI._SceneViewInspector"] > QFrame {
		background-color: $overlayBackground;
		border: 1px solid $overlayBorderColor;
		border-radius: 7px;
		padding: 4px 8px;
	}

	/* Breadcrumbs & Pinning */

	QWidget[gafferClass="GafferUI.BreadCrumbsWidget"] {
		background-color: #16181c;
		border: 1px solid #2e3139;
		border-radius: 5px;
		padding: 1px 4px;
	}

	QFrame[gafferClass="GafferUI.CompoundEditor._PinningWidget"] {
		background-color: transparent;
		border-radius: 4px;
	}

	/* Progress bars */

	QProgressBar {
		background-color: #25282f;
		border: 1px solid #323640;
		border-radius: 4px;
		height: 8px;
		padding: 0px;
		text-align: center;
	}

	QProgressBar::chunk:horizontal {
		background-color: $brightColor;
		border-radius: 3px;
	}

	/* Timeline bar */

	*[gafferClass="GafferUI.Timeline"] {
		background-color: #17191d;
		border-top: 1px solid $borderColor;
	}
""" + controlIconsQss

class CalmTheme( GafferUI.Theme ) :

	name = "calm"
	label = "Calm"
	description = "Neutral low-chroma graphite UI with modern flat chrome, azure selection ring, two-line node cards, monochrome node glyphs, typed port shapes and weighted grey wires."
	apiVersion = 1

	def styleSheet( self ) :

		colors = {
			"backgroundDarkest" : ( 17, 18, 21 ),
			"backgroundDarker" : ( 22, 24, 28 ),

			"backgroundDark" : ( 25, 27, 31 ),
			"backgroundDarkTransparent" : ( 24, 26, 30, 224 ),
			"backgroundDarkHighlight" : ( 38, 40, 46 ),

			"backgroundLowlight" : ( 27, 29, 33 ),
			"backgroundMidLowlight" : ( 28, 30, 35 ),
			"background" : ( 29, 31, 35 ),
			"backgroundAlt" : ( 27, 29, 33 ),
			"backgroundHighlight" : ( 42, 44, 50 ),

			"backgroundRaisedLowlight" : ( 32, 34, 39 ),
			"backgroundRaised" : ( 35, 37, 42 ),
			"backgroundRaisedAlt" : ( 32, 34, 39 ),
			"backgroundRaisedHighlight" : ( 47, 50, 56 ),

			"valueEditorBackgroundReadOnly" : ( 28, 30, 35 ),

			"backgroundLightLowlight" : ( 38, 41, 47 ),
			"backgroundLight" : ( 43, 46, 53 ),
			"backgroundLightHighlight" : ( 54, 58, 66 ),

			"backgroundLighter" : ( 68, 72, 82 ),

			"brightColor" : ( 90, 162, 240 ),
			"brightColorTransparent" : ( 90, 162, 240, 88 ),
			"brightColorForeground" : ( 11, 18, 32 ),

			"foreground" : ( 228, 230, 234 ),
			"foregroundFaded" : ( 146, 152, 162 ),
			"foregroundHighlighted" : ( 122, 181, 244 ),

			"borderColor" : ( 43, 46, 52 ),

			"errorColor" : ( 242, 96, 90 ),
			"animatedColor" : ( 44, 47, 55 ),

			"foregroundError" : ( 242, 96, 90 ),
			"foregroundWarning" : ( 233, 162, 59 ),
			"foregroundInfo" : ( 127, 179, 255 ),
			"foregroundDebug" : ( 146, 152, 162 ),

			"tintLighterSubtle" : ( 255, 255, 255, 8 ),
			"tintLighter" : ( 255, 255, 255, 16 ),
			"tintLighterStrong" : ( 255, 255, 255, 32 ),
			"tintLighterStronger" : ( 255, 255, 255, 84 ),
			"tintDarkerSubtle" : ( 0, 0, 0, 8 ),
			"tintDarker" : ( 0, 0, 0, 16 ),
			"tintDarkerStrong" : ( 0, 0, 0, 32 ),
			"tintDarkerStronger" : ( 0, 0, 0, 64 ),

			"backgroundLightHighlightAdjoined" : ( 52, 55, 62 ),
			"backgroundDarkHighlightAdjoined" : ( 45, 48, 54 ),

			"inspectorSourceUpstream" : ( 255, 255, 255, 16 ),
			"inspectorSourceEditScope" : ( 90, 162, 240, 48 ),
			"inspectorSourceDownstream" : ( 233, 162, 59, 64 ),

			"diffA" : ( 180, 68, 64, 70 ),
			"diffB" : ( 76, 138, 96, 70 ),
			"diffAB" : ( 143, 149, 158, 50 ),
			"diffOther" : ( 90, 162, 240, 32 ),

			"overlayBackground" : ( 22, 24, 28, 232 ),
			"overlayBorderColor" : ( 52, 56, 65, 240 ),

			"menuBarButtonBorder" : ( 53, 57, 66 ),
			"menuBarButtonHighlight" : ( 49, 53, 62 ),
			"menuBarButtonBackground" : ( 38, 41, 48 ),
			"menuBarButtonLowlight" : ( 35, 38, 44 ),

			"editScopeButtonBorder" : ( 52, 86, 124 ),
			"editScopeButtonBorderHighlight" : ( 74, 118, 166 ),
			"editScopeButtonHighlight" : ( 42, 68, 98 ),
			"editScopeButtonBackground" : ( 31, 50, 72 ),
			"editScopeButtonLowlight" : ( 28, 45, 65 ),

			"sliderTickColor" : ( 115, 121, 132 ),
			"sliderTrackColor" : ( 48, 51, 59, 255 ),
			"sliderFillColor" : ( 90, 162, 240, 255 ),
			"sliderHandleColor" : ( 232, 236, 242 ),
			"sliderHandleHighlightColor" : ( 90, 162, 240 ),
			"sliderHandleBorderColor" : ( 17, 18, 21 ),
			"timelinePlayheadColor" : ( 228, 230, 234 ),
			"timelineHoverPlayheadColor" : ( 110, 116, 126 ),
		}

		variables = {
			"roundedCornerRadius" : "6px",
			"widgetCornerRadius" : "5px",
			"controlCornerRadius" : "4px",
			"toolOverlayInset" : "44px",
			"font" : "11px",
			"monospaceFontFamily" : '"JetBrains Mono", "Menlo", "SFMono-Regular", "Consolas", "Liberation Mono", monospace',
			"monospaceFontSize" : "11px",
		}

		return GafferUI.Themes.StyleSheet(
			colors = colors,
			variables = variables,
			extraStyleSheet = _buildExtraStyleSheet(),
		)

	def configureStyle( self, style ) :

		if not isinstance( style, GafferUI.StandardStyle ) :
			return

		Color = GafferUI.StandardStyle.Color

		coreColors = {
			"BackgroundColor" : "#1b1c1f",
			"SunkenColor" : "#17181a",
			"RaisedColor" : "#2a2b2e",
			"ForegroundColor" : "#e4e6e9",
			"HighlightColor" : "#5aa2f0",
			"ConnectionColor" : "#656a72",
			"AuxiliaryConnectionColor" : "#474b52",
			"AnimationCurveColor" : "#e4e6e9",
			"FocusRegionColor" : "#5aa2f0",
			"DisabledBlendColor" : "#1b1c1f",
			"BypassLineColor" : "#5a5e66",
			"BypassLineActiveColor" : "#8f959e",
			"BypassLineDynamicColor" : "#e9a23b",
			"XAxisColor" : "#c5625c",
			"YAxisColor" : "#6fa66f",
			"ZAxisColor" : "#5f88c6",
			"NodeBorderColor" : "#3f434c",
		}

		for tokenName, hexValue in coreColors.items() :
			if hasattr( Color, tokenName ) :
				style.setColor( getattr( Color, tokenName ), _rgb( hexValue ) )

		if hasattr( style, "setNodeHighlightMode" ) :
			style.setNodeHighlightMode( GafferUI.StandardStyle.NodeHighlightMode.Ring )
			style.setNodeRingWidth( 2.2 )
			style.setNodeRingOffset( 4.0 )

		if hasattr( style, "setNodeFocusMode" ) :
			style.setNodeFocusMode( GafferUI.StandardStyle.NodeFocusMode.Badge )

		if hasattr( style, "setBackdropCornerRadius" ) :
			style.setBackdropCornerRadius( 1.0 )

		if hasattr( style, "setConnectionWidth" ) :
			style.setConnectionWidth( 2.2, 0.5 )
		if hasattr( style, "setAuxiliaryConnectionWidth" ) :
			style.setAuxiliaryConnectionWidth( 0.14 )
		if hasattr( style, "setConnectionDashPattern" ) :
			style.setConnectionDashPattern( 1.4, 1.0 )

	def registerMetadata( self ) :

		# 1. Remove stock per-type rainbow node/port/wire colours (v3 colour contract)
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
		for targetPath, key in deregisterTargets :
			try :
				Gaffer.Metadata.deregisterValue( _resolve( targetPath ), key )
			except ( ImportError, AttributeError ) :
				pass

		# 2. Modern node card proportions, two-line type subtitle, neutral backdrops and uniform neutral port colour
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:minWidth", 14.0 )
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:padding", 1.2 )
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:typeLabelVisible", True )
		Gaffer.Metadata.registerValue( Gaffer.Backdrop, "nodeGadget:color", _rgb( "#222429" ) )
		Gaffer.Metadata.registerValue( Gaffer.Plug, "nodule:color", _rgb( "#8f959e" ) )

		# 3. Port shapes encode plug type (G5)
		noduleShapes = (
			( "GafferScene.ScenePlug", "capsule" ),
			( "GafferImage.ImagePlug", "capsule" ),
			( "GafferScene.FilterPlug", "diamond" ),
			( "GafferDispatch.TaskNode.TaskPlug", "capsule" ),
			( "Gaffer.Color3fPlug", "ring" ),
		)
		for targetPath, shape in noduleShapes :
			try :
				Gaffer.Metadata.registerValue( _resolve( targetPath ), "nodule:shape", shape )
			except ( ImportError, AttributeError ) :
				pass

		# 4. Wire weight by plug type; only task wires are dashed (G14)
		connectionWidths = (
			( "GafferScene.ScenePlug", 1.45 ),
			( "GafferImage.ImagePlug", 1.35 ),
			( "GafferScene.FilterPlug", 0.9 ),
			( "GafferDispatch.TaskNode.TaskPlug", 1.0 ),
			( "Gaffer.FloatPlug", 0.8 ),
			( "Gaffer.IntPlug", 0.8 ),
			( "Gaffer.BoolPlug", 0.8 ),
			( "Gaffer.StringPlug", 0.8 ),
			( "Gaffer.V2fPlug", 0.8 ),
			( "Gaffer.V3fPlug", 0.8 ),
			( "Gaffer.Color3fPlug", 0.8 ),
		)
		for targetPath, width in connectionWidths :
			try :
				Gaffer.Metadata.registerValue( _resolve( targetPath ), "connectionGadget:width", width )
			except ( ImportError, AttributeError ) :
				pass

		try :
			Gaffer.Metadata.registerValue( _resolve( "GafferDispatch.TaskNode.TaskPlug" ), "connectionGadget:style", "dashed" )
		except ( ImportError, AttributeError ) :
			pass

		# 5. Graph Editor and Viewer background colours (G29, V16)
		Gaffer.Metadata.registerValue( "graphEditor", "backgroundColor", _rgb( "#1b1c1f" ) )
		Gaffer.Metadata.registerValue( "viewer", "backgroundColor", _rgb( "#202124" ) )

		# 6. Tool overlay colours (V7 white render region, V9 neutral light gizmos)
		Gaffer.Metadata.registerValue( "cropWindowTool", "borderColor", _rgb( "#e4e6e9" ) )
		Gaffer.Metadata.registerValue( "cropWindowTool", "maskColor", imath.Color4f( 0.0, 0.0, 0.0, 0.35 ) )
		Gaffer.Metadata.registerValue( "lightTool", "color", _rgb( "#dcdcdc" ) )
		Gaffer.Metadata.registerValue( "lightTool", "arcColor", _rgb( "#5aa2f0" ) )
		Gaffer.Metadata.registerValue( "lightTool", "disabledColor", _rgb( "#6b6f76" ) )

		# 7. Monochrome 14px family glyphs (G1/G2)
		nodeGlyphs = (
			( "GafferScene.SceneReader", "calmGlyphSource.png" ),
			( "GafferScene.SceneNode", "calmGlyphScene.png" ),
			( "GafferScene.Group", "calmGlyphGroup.png" ),
			( "GafferScene.Prune", "calmGlyphPrune.png" ),
			( "GafferScene.Transform", "calmGlyphTransform.png" ),
			( "GafferScene.Constraint", "calmGlyphTransform.png" ),
			( "GafferScene.Light", "calmGlyphLight.png" ),
			( "GafferScene.Camera", "calmGlyphCamera.png" ),
			( "GafferScene.Shader", "calmGlyphShader.png" ),
			( "GafferScene.ShaderAssignment", "calmGlyphLook.png" ),
			( "GafferScene.Filter", "calmGlyphFilter.png" ),
			( "GafferScene.GlobalsProcessor", "calmGlyphGlobals.png" ),
			( "GafferScene.Outputs", "calmGlyphOutput.png" ),
			( "GafferScene.InteractiveRender", "calmGlyphRender.png" ),
			( "GafferDispatch.TaskNode", "calmGlyphTask.png" ),
			( "Gaffer.Expression", "calmGlyphExpression.png" ),
			( "Gaffer.Random", "calmGlyphExpression.png" ),
			( "Gaffer.Animation", "calmGlyphExpression.png" ),
			( "Gaffer.Spreadsheet", "calmGlyphSpreadsheet.png" ),
			( "Gaffer.SubGraph", "calmGlyphBox.png" ),
			( "Gaffer.EditScope", "calmGlyphEditScope.png" ),
			( "GafferImage.ImageNode", "calmGlyphImage.png" ),
		)
		for targetPath, iconFile in nodeGlyphs :
			try :
				target = _resolve( targetPath )
				Gaffer.Metadata.registerValue( target, "icon", iconFile )
				Gaffer.Metadata.registerValue( target, "iconScale", 1.55 )
			except ( ImportError, AttributeError ) :
				pass
