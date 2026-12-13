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
	QLabel#gafferPlugLabel[gafferShowValueChangedIndicator="true"][gafferValueChanged="true"] {{
		background-image: url({gfx}/calmValueChanged.png);
		background-repeat: no-repeat;
		background-position: left center;
		color: #e4e6e9;
	}}

	QCheckBox#gafferCollapsibleToggle::indicator {{
		width: 12px;
		height: 12px;
		background-color: transparent;
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:unchecked {{
		image: url({gfx}/calmArrowDown.png);
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:checked {{
		image: url({gfx}/calmArrowRight.png);
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:unchecked:hover,
	QCheckBox#gafferCollapsibleToggle::indicator:unchecked:focus {{
		image: url({gfx}/calmArrowDownHover.png);
	}}
	QCheckBox#gafferCollapsibleToggle::indicator:checked:hover,
	QCheckBox#gafferCollapsibleToggle::indicator:checked:focus {{
		image: url({gfx}/calmArrowRightHover.png);
	}}

	QTreeView::branch:closed:has-children {{
		image: url({gfx}/calmArrowRight.png);
	}}
	QTreeView::branch:open:has-children {{
		image: url({gfx}/calmArrowDown.png);
	}}

	QCheckBox::indicator {{
		width: 18px;
		height: 18px;
		background-color: transparent;
		border-radius: 3px;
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
		width: 30px;
		height: 16px;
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
	/* Calm (v3) exact Graphite tonal surfaces & modern chrome               */
	/* Surfaces: s0=#111214 s1=#17181a s2=#1c1d20 s3=#222326 s4=#292a2e      */
	/*           s5=#313337 s6=#4a4d53 border=#2e3034 accent=#5aa2f0         */
	/* ===================================================================== */

	*[gafferClasses~="GafferUI.Window"] {
		background-color: #17181a;
		border: none;
		color: #e4e6e9;
		font-family: "Inter", "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
		font-size: 12px;
	}

	QLabel, QCheckBox, QPushButton, QComboBox, QMenu, QMenuBar,
	QTabBar, QLineEdit, QAbstractItemView, QPlainTextEdit, QDateTimeEdit {
		font-family: "Inter", "Segoe UI", "Helvetica Neue", "Arial", sans-serif;
		font-size: 12px;
		color: #e4e6e9;
		selection-background-color: #24476e;
		selection-color: #e4e6e9;
	}

	QLabel#gafferPlugLabel {
		color: #a2a6ad;
	}

	/* Menu bar (#111214) */

	QMenuBar, #gafferMenuBarWidgetContainer {
		background-color: #111214;
		border-bottom: 1px solid #2e3034;
		font-weight: 500;
		min-height: 30px;
		padding: 0px 6px;
	}

	QMenuBar::item {
		background-color: transparent;
		color: #e4e6e9;
		padding: 5px 11px;
		border-radius: 3px;
		margin: 3px 1px;
	}

	QMenuBar::item:selected, QMenuBar::item:pressed {
		background-color: #5aa2f0;
		color: #0b1220;
	}

	QMenu {
		background-color: #313337;
		border: 1px solid #4a4d53;
		border-radius: 5px;
		padding: 5px;
	}

	QMenu::item {
		color: #e4e6e9;
		padding: 5px 24px 5px 22px;
		border-radius: 3px;
		margin: 1px 0px;
	}

	QMenu::item:selected {
		background-color: #5aa2f0;
		color: #0b1220;
	}

	QMenu::item:disabled {
		color: #6b6f76;
	}

	QMenu::separator {
		height: 1px;
		background-color: #4a4d53;
		margin: 4px 6px;
	}

	QLabel#gafferMenuTitle {
		background-color: #222326;
		color: #a2a6ad;
		font-weight: 600;
		padding: 6px 20px;
		border-bottom: 1px solid #2e3034;
		margin-bottom: 4px;
	}

	QLabel#gafferMenuLabeledDivider {
		background-color: transparent;
		color: #a2a6ad;
		font-weight: 600;
		font-size: 11px;
		padding: 5px 16px 3px 16px;
	}

	/* Floating rounded #222326 panes with #1c1d20 tab strips */

	QTabWidget {
		background-color: #1c1d20;
	}

	QTabWidget::pane {
		background-color: #222326;
		top: 0px;
		border: none;
		border-bottom-left-radius: 6px;
		border-bottom-right-radius: 6px;
		border-top-right-radius: 6px;
	}

	QTabWidget[gafferHighlighted="true"]::pane {
		border: 1px solid #5aa2f0;
		top: 0px;
	}

	QTabBar {
		background-color: #1c1d20;
		font-weight: 500;
	}

	QTabBar::tab {
		color: #a2a6ad;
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
		color: #e4e6e9;
		background-color: #222326;
		border: none;
		border-top: 2px solid #5aa2f0;
		font-weight: 500;
	}

	QTabBar::tab:!selected {
		color: #a2a6ad;
		background-color: transparent;
		border: none;
		border-top: 2px solid transparent;
	}

	QTabBar::tab:!selected:hover {
		color: #e4e6e9;
		background-color: #35373c;
	}

	/* Nested subtabs (Node Editor: Parameters | Transform | Visualisation | Node) */

	QTabWidget QTabWidget {
		background-color: transparent;
	}

	QTabWidget QTabWidget::pane {
		background-color: #222326;
		border: none;
		border-top: 1px solid #2e3034;
		border-radius: 0px;
		top: -1px;
	}

	QTabWidget QTabWidget > QTabBar {
		background-color: transparent;
	}

	QTabWidget QTabWidget > QTabBar::tab {
		color: #a2a6ad;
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
		color: #e4e6e9;
		background-color: #292a2e;
		border: none;
		border-top: none;
		border-bottom: 2px solid #5aa2f0;
	}

	QTabWidget QTabWidget > QTabBar::tab:!selected {
		color: #a2a6ad;
		background-color: transparent;
		border: none;
		border-bottom: 2px solid transparent;
	}

	QTabWidget QTabWidget > QTabBar::tab:!selected:hover {
		color: #e4e6e9;
		background-color: #292a2e;
	}

	/* Splitters: clean 4px #17181a panel gutters */

	QSplitter::handle:vertical {
		height: 4px;
		background-color: #17181a;
		border: none;
		margin: 0px;
		padding: 0px;
	}

	QSplitter::handle:horizontal {
		width: 4px;
		background-color: #17181a;
		border: none;
		margin: 0px;
		padding: 0px;
	}

	QSplitter::handle:hover {
		background-color: #5aa2f0;
	}

	/* Node Editor Collapsible section bars (full-width #292a2e rounded pills) */

	QCheckBox#gafferCollapsibleToggle {
		background-color: #292a2e;
		color: #e4e6e9;
		font-weight: 600;
		font-size: 13px;
		border-radius: 4px;
		padding: 5px 10px;
		margin: 3px 2px 2px 2px;
		min-height: 20px;
	}

	QCheckBox#gafferCollapsibleToggle:checked {
		color: #a2a6ad;
		font-weight: 500;
	}

	QCheckBox#gafferCollapsibleToggle:hover {
		background-color: #313337;
		color: #e4e6e9;
	}

	/* Soft #313337 input fields on #222326 surfaces */

	QLineEdit, QPlainTextEdit {
		background-color: #313337;
		color: #e4e6e9;
		border: 1px solid transparent;
		border-radius: 3px;
		padding: 2px 7px;
		min-height: 20px;
	}

	QLineEdit[gafferClass="GafferUI.NumericWidget"] {
		font-family: $monospaceFontFamily;
		font-size: 12px;
	}

	QLineEdit[readOnly="true"], QPlainTextEdit[readOnly="true"] {
		background-color: #2a2b2f;
		color: #a2a6ad;
		border: 1px solid transparent;
		padding: 2px 7px;
	}

	QLineEdit:focus, QPlainTextEdit[readOnly="false"]:focus, QLineEdit[gafferHighlighted="true"] {
		background-color: #313337;
		border: 1px solid #5aa2f0;
		padding: 2px 7px;
	}

	QLineEdit[gafferError="true"], QPlainTextEdit[gafferError="true"] {
		background-color: #462c2d;
		border: 1px solid #f2605a;
		color: #ffd9d6;
	}

	QLineEdit[gafferAnimated="true"] {
		background-color: #383a40;
		color: #e4e6e9;
		border: 1px solid #4a4d53;
		padding: 2px 7px;
	}

	#gafferSearchField {
		background-color: #313337;
		border: 1px solid transparent;
		border-radius: 4px;
		min-height: 24px;
		height: 24px;
		padding-left: 24px;
		padding-right: 8px;
		margin: 4px;
	}

	#gafferSearchField:focus {
		border: 1px solid #5aa2f0;
	}

	/* Flat tonal buttons & dropdowns (#313337 / #3d3f44) */

	QPushButton[gafferWithFrame="true"],
	QComboBox,
	QPushButton[gafferWithFrame="true"][gafferThinButton="true"],
	*[gafferPlugValueWidget="true"] QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"] {
		background-color: #313337;
		color: #e4e6e9;
		border: 1px solid #3c3f45;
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
		background-color: #3e4147;
		border-color: #4a4d53;
	}

	QPushButton[gafferWithFrame="true"]:focus,
	QComboBox:focus {
		border-color: #5aa2f0;
	}

	QPushButton[gafferWithFrame="true"]:pressed {
		background-color: #5aa2f0;
		border-color: #5aa2f0;
		color: #0b1220;
	}

	QPushButton[gafferWithFrame="true"]:disabled,
	QPushButton[gafferWithFrame="true"][gafferClass="GafferUI.MenuButton"]:disabled,
	QPushButton[gafferWithFrame="true"][gafferUnclickable="true"] {
		background-color: #27282c;
		border-color: #2e3034;
		color: #6b6f76;
	}

	#gafferMenuBarWidgetContainer QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"] {
		background-color: #292a2e;
		border: 1px solid #2e3034;
		border-radius: 4px;
		padding: 2px 22px 2px 9px;
		min-height: 18px;
		margin: 2px 1px;
	}

	#gafferMenuBarWidgetContainer QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover {
		background-color: #313337;
		border-color: #4a4d53;
	}

	*[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"],
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"] {
		background-color: #292a2e;
		border: 1px solid #3b3e45;
		border-radius: 5px;
		color: #e4e6e9;
		padding: 2px 22px 2px 9px;
		min-height: 18px;
	}

	*[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover,
	#gafferMenuBarWidgetContainer *[gafferClass="GafferUI.EditScopeUI.EditScopePlugValueWidget"] QPushButton[gafferWithFrame="true"][gafferMenuIndicator="true"]:hover {
		background-color: #313337;
		border-color: #5aa2f0;
	}

	QComboBox {
		padding: 2px 7px;
	}

	QComboBox QAbstractItemView {
		background-color: #313337;
		border: 1px solid #4a4d53;
		border-radius: 4px;
		selection-background-color: #5aa2f0;
		selection-color: #0b1220;
		padding: 3px;
	}

	/* HierarchyView & TreeViews (#222326, #292a2e headers, #24476e selection + left accent) */

	QTreeView {
		background-color: #222326;
		border: none;
		padding: 0px;
		alternate-background-color: #26272a;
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
		background-color: #35373c;
	}

	QTreeView::branch:selected,
	QTreeView::branch:selected:active,
	QTreeView::branch:selected:!active {
		background-color: #24476e;
	}

	QTreeView::item:selected,
	QTreeView::item:selected:active,
	QTreeView::item:selected:!active {
		background-color: #24476e;
		border-left: 3px solid #5aa2f0;
		color: #e4e6e9;
	}

	QHeaderView::section {
		background-color: #292a2e;
		color: #a2a6ad;
		font-weight: 500;
		font-size: 11px;
		border: none;
		border-bottom: 1px solid #2e3034;
		padding: 5px 8px;
		margin: 0px;
	}

	_TableView {
		background-color: #222326;
		gridline-color: #2e3034;
		border: none;
	}

	_TableView::item:selected, QTableView::item:selected {
		background-color: #24476e;
		color: #e4e6e9;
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
		background-color: #4a4d53;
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
		background-color: #6b6f76;
	}

	QScrollBar::handle:pressed {
		background-color: #5aa2f0;
	}

	/* Dark glass tooltips */

	QToolTip {
		background-color: #17181a;
		color: #e4e6e9;
		border: 1px solid #4a4d53;
		border-radius: 5px;
		padding: 5px 8px;
	}

	/* Viewer toolbar & floating tool rail (#262629 toolbar, #222326 tool rail, #5aa2f0 active tool) */

	*[gafferClass="GafferUI.Viewer"] *[gafferClass="GafferUI.StandardNodeToolbar"],
	*[gafferClass="GafferUI.Viewer"] *[gafferClass="GafferUI.Viewer._Toolbar"] {
		background-color: #262629;
		border-bottom: 1px solid #2e3034;
	}

	*[gafferClass="GafferUI.Viewer._ToolChooser"] {
		background-color: rgba(34, 35, 38, 232);
		border: 1px solid #2e3034;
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
		background-color: #5aa2f0;
		border-color: #5aa2f0;
	}

	QCheckBox[gafferDisplayMode="Tool"]:hover {
		border-color: #4a4d53;
		border-width: 1px;
		padding-left: 3px;
		background-color: #313337;
	}

	QCheckBox[gafferDisplayMode="Tool"]:checked:hover {
		background-color: #7ab5f4;
		border-color: #7ab5f4;
	}

	#gafferColorInspector,
	*[gafferClass="GafferSceneUI.TransformToolUI._SelectionWidget"],
	*[gafferClass="GafferSceneUI.CropWindowToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI.TransformToolUI._TargetTipWidget"] > QFrame,
	*[gafferClass="GafferSceneUI.InteractiveRenderUI._ViewRenderControlUI"] > QFrame,
	*[gafferClass="GafferSceneUI.ImageSelectionToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI.PaintToolUI._StatusWidget"],
	*[gafferClass="GafferSceneUI._SceneViewInspector"] > QFrame {
		background-color: rgba(17, 18, 20, 210);
		border: 1px solid rgba(255, 255, 255, 20);
		border-radius: 7px;
		padding: 5px 10px;
	}

	/* Breadcrumbs & Pinning */

	QWidget[gafferClass="GafferUI.BreadCrumbsWidget"] {
		background-color: #222326;
		border: 1px solid #4a4d53;
		border-radius: 7px;
		padding: 2px 6px;
	}

	QFrame[gafferClass="GafferUI.CompoundEditor._PinningWidget"] {
		background-color: transparent;
		border-radius: 4px;
	}

	/* Progress bars */

	QProgressBar {
		background-color: #2e3034;
		border: none;
		border-radius: 3px;
		height: 6px;
		padding: 0px;
		text-align: center;
	}

	QProgressBar::chunk:horizontal {
		background-color: #5aa2f0;
		border-radius: 3px;
	}

	/* Timeline bar (#17181a, #292a2e transport pills, crisp frame inputs) */

	*[gafferClass="GafferUI.Timeline"] {
		background-color: #17181a;
		border-top: 1px solid #2e3034;
		min-height: 40px;
	}

	*[gafferClass="GafferUI.Timeline"] QLineEdit {
		background-color: #292a2e;
		border: 1px solid #2e3034;
		border-radius: 3px;
		padding: 1px 1px;
		font-size: 11px;
		min-height: 20px;
	}

	*[gafferClass="GafferUI.Timeline"] QLineEdit:focus {
		background-color: #313337;
		border-color: #5aa2f0;
	}

	*[gafferClass="GafferUI.Timeline"] QPushButton {
		background-color: #292a2e;
		border: 1px solid #2e3034;
		border-radius: 3px;
		padding: 3px 6px;
		min-width: 24px;
		min-height: 22px;
	}

	*[gafferClass="GafferUI.Timeline"] QPushButton:hover {
		background-color: #313337;
		border-color: #4a4d53;
	}

	/* Node Editor header polish */

	*[gafferClass="GafferUI.NodeEditor"] QLabel[gafferClass="GafferUI.Label"] {
		color: #a2a6ad;
		font-size: 11px;
		padding-right: 4px;
	}

	*[gafferClass="GafferUI.NodeEditor"] QLineEdit[gafferClass="GafferUI.NameWidget"] {
		background-color: transparent;
		border: 1px solid transparent;
		font-size: 13px;
		font-weight: 600;
		color: #e4e6e9;
		padding: 1px 4px;
	}

	*[gafferClass="GafferUI.NodeEditor"] QLineEdit[gafferClass="GafferUI.NameWidget"]:hover {
		background-color: #292a2e;
		border-color: #3b3d42;
	}

	*[gafferClass="GafferUI.NodeEditor"] QLineEdit[gafferClass="GafferUI.NameWidget"]:focus {
		background-color: #313337;
		border-color: #5aa2f0;
	}

	/* Animation Editor, UV Inspector, Python Editor & Inspector tab consistency */

	*[gafferClass="GafferUI.AnimationEditor"],
	*[gafferClass="GafferSceneUI.UVInspector"],
	*[gafferClass="GafferImageUI.ImageInspector"],
	*[gafferClass="GafferUI.PythonEditor"],
	*[gafferClass="GafferDispatchUI.LocalJobs"] {
		background-color: #222326;
	}

	*[gafferClass="GafferUI.AnimationEditor"] QWidget,
	*[gafferClass="GafferSceneUI.UVInspector"] QFrame {
		background-color: #222326;
	}

	*[gafferClass="GafferUI.PythonEditor"] QPlainTextEdit {
		background-color: #1b1c1f;
		color: #e4e6e9;
		border: 1px solid #2e3034;
		font-family: $monospaceFontFamily;
		font-size: 12px;
	}

	/* PlugValueWidget label indentation & row breathing room */

	*[gafferClass="GafferUI.PlugLayout"] {
		background-color: #222326;
	}
""" + controlIconsQss

class CalmTheme( GafferUI.Theme ) :

	name = "calm"
	label = "Calm"
	description = "Neutral low-chroma graphite UI matching v3-calm boards: #222326 tonal panes, #313337 fields, #383838 neutral viewer, #1b1c1f dot-grid graph, two-line cards, badges, typed ports, and azure selection ring."
	apiVersion = 1

	def styleSheet( self ) :

		colors = {
			"backgroundDarkest" : ( 17, 18, 20 ),
			"backgroundDarker" : ( 23, 24, 26 ),

			"backgroundDark" : ( 28, 29, 32 ),
			"backgroundDarkTransparent" : ( 28, 29, 32, 224 ),
			"backgroundDarkHighlight" : ( 39, 40, 43 ),

			"backgroundLowlight" : ( 30, 31, 33 ),
			"backgroundMidLowlight" : ( 32, 33, 36 ),
			"background" : ( 34, 35, 38 ),
			"backgroundAlt" : ( 31, 32, 35 ),
			"backgroundHighlight" : ( 45, 46, 49 ),

			"backgroundRaisedLowlight" : ( 36, 37, 40 ),
			"backgroundRaised" : ( 41, 42, 46 ),
			"backgroundRaisedAlt" : ( 38, 39, 42 ),
			"backgroundRaisedHighlight" : ( 52, 53, 56 ),

			"valueEditorBackgroundReadOnly" : ( 42, 43, 46 ),

			"backgroundLightLowlight" : ( 43, 45, 48 ),
			"backgroundLight" : ( 49, 51, 55 ),
			"backgroundLightHighlight" : ( 59, 61, 65 ),

			"backgroundLighter" : ( 74, 77, 83 ),

			"brightColor" : ( 90, 162, 240 ),
			"brightColorTransparent" : ( 90, 162, 240, 96 ),
			"brightColorForeground" : ( 11, 18, 32 ),

			"foreground" : ( 228, 230, 233 ),
			"foregroundFaded" : ( 162, 166, 173 ),
			"foregroundHighlighted" : ( 122, 181, 244 ),

			"borderColor" : ( 46, 48, 52 ),

			"errorColor" : ( 242, 96, 90 ),
			"animatedColor" : ( 56, 58, 64 ),

			"foregroundError" : ( 242, 96, 90 ),
			"foregroundWarning" : ( 233, 162, 59 ),
			"foregroundInfo" : ( 162, 166, 173 ),
			"foregroundDebug" : ( 162, 166, 173 ),

			"tintLighterSubtle" : ( 255, 255, 255, 10 ),
			"tintLighter" : ( 255, 255, 255, 20 ),
			"tintLighterStrong" : ( 255, 255, 255, 40 ),
			"tintLighterStronger" : ( 255, 255, 255, 100 ),
			"tintDarkerSubtle" : ( 0, 0, 0, 10 ),
			"tintDarker" : ( 0, 0, 0, 20 ),
			"tintDarkerStrong" : ( 0, 0, 0, 40 ),
			"tintDarkerStronger" : ( 0, 0, 0, 70 ),

			"backgroundLightHighlightAdjoined" : ( 55, 57, 61 ),
			"backgroundDarkHighlightAdjoined" : ( 50, 51, 54 ),

			"inspectorSourceUpstream" : ( 255, 255, 255, 18 ),
			"inspectorSourceEditScope" : ( 90, 162, 240, 48 ),
			"inspectorSourceDownstream" : ( 233, 162, 59, 64 ),

			"diffA" : ( 180, 68, 64, 70 ),
			"diffB" : ( 76, 138, 96, 70 ),
			"diffAB" : ( 143, 149, 158, 50 ),
			"diffOther" : ( 90, 162, 240, 32 ),

			"overlayBackground" : ( 17, 18, 20, 210 ),
			"overlayBorderColor" : ( 74, 77, 83, 160 ),

			"menuBarButtonBorder" : ( 46, 48, 52 ),
			"menuBarButtonHighlight" : ( 56, 58, 64 ),
			"menuBarButtonBackground" : ( 41, 42, 46 ),
			"menuBarButtonLowlight" : ( 36, 37, 40 ),

			"editScopeButtonBorder" : ( 59, 62, 69 ),
			"editScopeButtonBorderHighlight" : ( 90, 162, 240 ),
			"editScopeButtonHighlight" : ( 49, 51, 55 ),
			"editScopeButtonBackground" : ( 41, 42, 46 ),
			"editScopeButtonLowlight" : ( 36, 37, 40 ),

			"sliderTickColor" : ( 143, 149, 158 ),
			"sliderTrackColor" : ( 23, 24, 26, 255 ),
			"sliderFillColor" : ( 90, 162, 240, 217 ),
			"sliderHandleColor" : ( 228, 230, 233 ),
			"sliderHandleHighlightColor" : ( 122, 181, 244 ),
			"sliderHandleBorderColor" : ( 34, 35, 38 ),
			"timelinePlayheadColor" : ( 228, 230, 233 ),
			"timelineHoverPlayheadColor" : ( 143, 149, 158 ),
		}

		variables = {
			"roundedCornerRadius" : "6px",
			"widgetCornerRadius" : "4px",
			"controlCornerRadius" : "3px",
			"toolOverlayInset" : "44px",
			"font" : "12px",
			"monospaceFontFamily" : '"JetBrains Mono", "Menlo", "SFMono-Regular", "Consolas", "Liberation Mono", monospace',
			"monospaceFontSize" : "12px",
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

		for tokenName, hexValue in coreColors.items() :
			if hasattr( Color, tokenName ) :
				style.setColor( getattr( Color, tokenName ), _rgb( hexValue ) )

		if hasattr( style, "setNodeHighlightMode" ) :
			style.setNodeHighlightMode( GafferUI.StandardStyle.NodeHighlightMode.Ring )
			style.setNodeRingWidth( 2.0 )
			style.setNodeRingOffset( 4.0 )

		if hasattr( style, "setNodeFocusMode" ) :
			style.setNodeFocusMode( GafferUI.StandardStyle.NodeFocusMode.Badge )

		if hasattr( style, "setBackdropCornerRadius" ) :
			style.setBackdropCornerRadius( 1.0 )

		if hasattr( style, "setGraphGridVisible" ) :
			style.setGraphGridVisible( True )

		if hasattr( style, "setConnectionWidth" ) :
			style.setConnectionWidth( 2.2, 0.5 )
		if hasattr( style, "setAuxiliaryConnectionWidth" ) :
			style.setAuxiliaryConnectionWidth( 0.14 )
		if hasattr( style, "setConnectionDashPattern" ) :
			style.setConnectionDashPattern( 1.4, 1.0 )

	def registerMetadata( self ) :

		# 1. Remove stock per-type rainbow node/port/wire colours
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

		# 2. Compact Houdini-inspired node card proportions, clear two-line hierarchy, neutral backdrops & crisp ports
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:minWidth", 11.5 )
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:padding", 0.72 )
		Gaffer.Metadata.registerValue( Gaffer.Node, "nodeGadget:typeLabelVisible", True )
		Gaffer.Metadata.registerValue( Gaffer.Backdrop, "nodeGadget:color", _rgb( "#232427" ) )
		Gaffer.Metadata.registerValue( Gaffer.Plug, "nodule:color", _rgb( "#b2bac7" ) )

		# Subtle Houdini-inspired left category accent bars (scannable families without loud body washes)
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
		for targetPath, hexAccent in nodeAccents :
			try :
				Gaffer.Metadata.registerValue( _resolve( targetPath ), "nodeGadget:accentColor", _rgb( hexAccent ) )
			except ( ImportError, AttributeError ) :
				pass

		# 3. Port shapes encode plug type
		noduleShapes = (
			( "GafferScene.ScenePlug", "capsule" ),
			( "GafferImage.ImagePlug", "capsule" ),
			( "GafferScene.FilterPlug", "diamond" ),
			( "GafferDispatch.TaskNode.TaskPlug", "hollowCapsule" ),
			( "Gaffer.Color3fPlug", "ring" ),
		)
		for targetPath, shape in noduleShapes :
			try :
				Gaffer.Metadata.registerValue( _resolve( targetPath ), "nodule:shape", shape )
			except ( ImportError, AttributeError ) :
				pass

		# 4. Wire weight by plug type; only task wires are dashed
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
		for targetPath, width in connectionWidths :
			try :
				Gaffer.Metadata.registerValue( _resolve( targetPath ), "connectionGadget:width", width )
			except ( ImportError, AttributeError ) :
				pass

		try :
			Gaffer.Metadata.registerValue( _resolve( "GafferDispatch.TaskNode.TaskPlug" ), "connectionGadget:style", "dashed" )
		except ( ImportError, AttributeError ) :
			pass

		# 5. Cohesive cool-graphite OpenGL viewport backgrounds across all tabs
		Gaffer.Metadata.registerValue( "graphEditor", "backgroundColor", _rgb( "#1b1c1f" ) )
		Gaffer.Metadata.registerValue( "viewer", "backgroundColor", _rgb( "#1d1f24" ) )
		Gaffer.Metadata.registerValue( "viewer", "sceneBackgroundColorTop", _rgb( "#2a2d34" ) )
		Gaffer.Metadata.registerValue( "viewer", "sceneBackgroundColorBottom", _rgb( "#1b1d22" ) )
		Gaffer.Metadata.registerValue( "uvInspector", "backgroundColor", _rgb( "#1d1f24" ) )
		Gaffer.Metadata.registerValue( "animationEditor", "backgroundColor", _rgb( "#1b1c1f" ) )

		# 6. Tool overlay colours (white render region, neutral light gizmos)
		Gaffer.Metadata.registerValue( "cropWindowTool", "borderColor", _rgb( "#e4e6e9" ) )
		Gaffer.Metadata.registerValue( "cropWindowTool", "maskColor", imath.Color4f( 0.0, 0.0, 0.0, 0.45 ) )
		Gaffer.Metadata.registerValue( "lightTool", "color", _rgb( "#dcdcdc" ) )
		Gaffer.Metadata.registerValue( "lightTool", "arcColor", _rgb( "#5aa2f0" ) )
		Gaffer.Metadata.registerValue( "lightTool", "disabledColor", _rgb( "#6b6f76" ) )

		# 7. Monochrome family glyphs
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

	def activate( self, applicationRoot ) :

		try :
			from . import _GraphOverlay
			_GraphOverlay.install( applicationRoot )
		except Exception :
			pass
