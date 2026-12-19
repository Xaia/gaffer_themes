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
import traceback

import imath

import IECore

import Gaffer

from PySide6 import QtWidgets

from . import _GafferUI
from . import _StyleSheet

Style = _GafferUI.Style
StandardStyle = _GafferUI.StandardStyle

__registeredStyles = {}
__currentStyleName = "classic"
__activeStyle = None

# Backwards-compatible aliases for environment variables or saved preferences.
__styleAliases = {
	"default" : "classic",
	"calm" : "dark",
}

def __defaultStyleSheet( self ) :

	return _StyleSheet._defaultStyleSheet()

def __defaultPalette( self ) :

	return None

def __defaultApply( self, widget ) :

	sheet = self.styleSheet()
	if sheet is not None :
		widget._qtWidget().setStyleSheet( sheet )

def __defaultActivate( self, applicationRoot ) :

	pass

def __defaultDeactivate( self, applicationRoot ) :

	pass

def __registerStyle( cls, name, label, creator, description = "" ) :

	if not isinstance( name, str ) or not name :
		raise ValueError( "Style name must be a non-empty string" )
	if not isinstance( label, str ) or not label :
		raise ValueError( "Style label must be a non-empty string" )
	if not ( isinstance( creator, str ) or callable( creator ) ) :
		raise TypeError( "Style creator must be a dotted callable path string or callable" )

	__registeredStyles[name] = {
		"label" : label,
		"creator" : creator,
		"description" : description,
	}

def __deregisterStyle( cls, name ) :

	if name == "classic" :
		raise ValueError( "Built-in style \"classic\" cannot be deregistered" )
	__registeredStyles.pop( name, None )

def __registeredStyleNames( cls ) :

	return tuple( __registeredStyles.keys() )

def __registeredStyleLabels( cls ) :

	return tuple( entry["label"] for entry in __registeredStyles.values() )

def __styleDescription( cls, name ) :

	entry = __registeredStyles.get( name )
	return entry["description"] if entry is not None else ""

def __currentStyleNameFn( cls ) :

	return __currentStyleName

def __activeStyleFn( cls ) :

	return __activeStyle

def __resolveAlias( name ) :

	if name in __registeredStyles :
		return name
	return __styleAliases.get( name, name )

def __selectedStyleName( cls, applicationRoot = None ) :

	envName = os.environ.get( "GAFFER_UI_STYLE", "" ).strip()
	if not envName :
		envName = os.environ.get( "GAFFER_UI_THEME", "" ).strip()

	if envName :
		requested = __resolveAlias( envName )
	elif (
		applicationRoot is not None
		and "preferences" in applicationRoot
		and "ui" in applicationRoot["preferences"]
	) :
		uiPrefs = applicationRoot["preferences"]["ui"]
		if "style" in uiPrefs :
			requested = __resolveAlias( uiPrefs["style"].getValue().strip() or "classic" )
		elif "theme" in uiPrefs :
			requested = __resolveAlias( uiPrefs["theme"].getValue().strip() or "classic" )
		else :
			requested = "classic"
	else :
		requested = "classic"

	if requested not in __registeredStyles :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Style",
			"Unknown style \"{}\"; falling back to \"classic\"".format( requested ),
		)
		return "classic"

	return requested

def __instantiateStyle( name ) :

	creator = __registeredStyles[name]["creator"]
	if isinstance( creator, str ) :
		if "." not in creator :
			raise ValueError( "Style creator path \"{}\" must include a module name".format( creator ) )
		moduleName, attrName = creator.rsplit( ".", 1 )
		module = importlib.import_module( moduleName )
		creator = getattr( module, attrName )

	return creator()

def __refreshLiveUI( applicationRoot ) :

	app = QtWidgets.QApplication.instance()
	if app is None :
		return

	import GafferUI

	# 1. Re-apply stylesheet to all open top-level windows, dialogues, menus,
	# and GLWidget overlays (the three widget roots that own a stylesheet in GafferUI).
	for topWidget in app.topLevelWidgets() :
		try :
			if isinstance( topWidget, QtWidgets.QMenu ) and topWidget.isVisible() :
				continue
			owner = GafferUI.Widget._owner( topWidget )
			if owner is not None :
				owner._setStyleSheet()
			for menuWidget in topWidget.findChildren( QtWidgets.QMenu ) :
				if not menuWidget.isVisible() :
					menuOwner = GafferUI.Widget._owner( menuWidget )
					if menuOwner is not None :
						menuOwner._setStyleSheet()
			for graphicsView in topWidget.findChildren( QtWidgets.QGraphicsView ) :
				glOwner = GafferUI.Widget._owner( graphicsView )
				if isinstance( glOwner, GafferUI.GLWidget ) :
					for overlay in getattr( glOwner, "_GLWidget__overlays", () ) :
						overlay._setStyleSheet()
			topWidget.update()
		except Exception :
			pass

	# 2. Refresh open GraphEditor, Viewer, AnimationEditor, and UVInspector viewports.
	if applicationRoot is None or "scripts" not in applicationRoot :
		return

	stockViewportBg = imath.Color3f( 0.26 )
	graphBg = Gaffer.Metadata.value( "graphEditor", "backgroundColor" ) or stockViewportBg
	animBg = Gaffer.Metadata.value( "animationEditor", "backgroundColor" ) or Gaffer.Metadata.value( "viewer", "backgroundColor" ) or stockViewportBg
	uvBg = Gaffer.Metadata.value( "uvInspector", "backgroundColor" ) or Gaffer.Metadata.value( "viewer", "backgroundColor" ) or stockViewportBg

	for script in applicationRoot["scripts"].children( Gaffer.ScriptNode ) :
		sw = GafferUI.ScriptWindow.acquire( script, createIfNecessary = False )
		if sw is None or sw.getLayout() is None :
			continue
		layout = sw.getLayout()

		for ge in layout.editors( GafferUI.GraphEditor ) :
			try :
				vp = ge.graphGadgetWidget().getViewportGadget()
				vp.setBackgroundColor( graphBg )
				ge.graphGadgetWidget()._qtWidget().update()
			except Exception :
				pass

		for viewer in layout.editors( GafferUI.Viewer ) :
			try :
				viewer.updateBackgroundColor()
			except Exception :
				pass

		for anim in layout.editors( GafferUI.AnimationEditor ) :
			try :
				for child in anim._qtWidget().findChildren( QtWidgets.QWidget ) :
					owner = GafferUI.Widget._owner( child )
					if isinstance( owner, GafferUI.GadgetWidget ) :
						owner.getViewportGadget().setBackgroundColor( animBg )
						child.update()
			except Exception :
				pass

		try :
			import GafferSceneUI
			for uv in layout.editors( GafferSceneUI.UVInspector ) :
				for child in uv._qtWidget().findChildren( QtWidgets.QWidget ) :
					owner = GafferUI.Widget._owner( child )
					if isinstance( owner, GafferUI.GadgetWidget ) :
						owner.getViewportGadget().setBackgroundColor( uvBg )
						child.update()
		except Exception :
			pass

	# 3. Force repaint of all open GadgetWidgets so GL scenes pick up the new Style immediately.
	for topWidget in app.topLevelWidgets() :
		for child in topWidget.findChildren( QtWidgets.QWidget ) :
			try :
				owner = GafferUI.Widget._owner( child )
				if isinstance( owner, GafferUI.GadgetWidget ) :
					vp = owner.getViewportGadget()
					if vp is not None :
						vp.renderRequestSignal()( vp )
					child.update()
			except Exception :
				pass

def __applyStyle( cls, name = None, applicationRoot = None ) :

	global __currentStyleName, __activeStyle

	requested = __resolveAlias( name ) if name is not None else cls.selectedStyleName( applicationRoot )
	if requested not in __registeredStyles :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Style",
			"Unknown style \"{}\"; falling back to \"classic\"".format( requested ),
		)
		requested = "classic"

	prevStyle = __activeStyle
	if prevStyle is not None :
		try :
			prevStyle.deactivate( applicationRoot )
		except Exception :
			IECore.msg(
				IECore.Msg.Level.Error,
				"GafferUI.Style",
				"Error deactivating previous style \"{}\":\n{}".format( __currentStyleName, traceback.format_exc() ),
			)

	if requested == "classic" :
		__currentStyleName = "classic"
		__activeStyle = None
		_StyleSheet._reset()
		Style.setDefaultStyle( StandardStyle() )
		__refreshLiveUI( applicationRoot )
		return __currentStyleName

	try :
		style = __instantiateStyle( requested )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Style",
			"Failed to create style \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)
		__currentStyleName = "classic"
		__activeStyle = None
		_StyleSheet._reset()
		Style.setDefaultStyle( StandardStyle() )
		__refreshLiveUI( applicationRoot )
		return __currentStyleName

	if not isinstance( style, Style ) :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Style",
			"Style \"{}\" creator did not return a GafferUI.Style instance; falling back to \"classic\"".format( requested ),
		)
		__currentStyleName = "classic"
		__activeStyle = None
		_StyleSheet._reset()
		Style.setDefaultStyle( StandardStyle() )
		__refreshLiveUI( applicationRoot )
		return __currentStyleName

	try :
		sheet = style.styleSheet()
		palette = style.palette()
		if sheet is not None :
			_StyleSheet._setActiveStyleSheet( sheet, palette = palette )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Style",
			"Error applying styleSheet() for style \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	try :
		Style.setDefaultStyle( style )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Style",
			"Error setting default style for \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	__activeStyle = style
	__currentStyleName = requested

	try :
		style.activate( applicationRoot )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Style",
			"Error activating style \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	__refreshLiveUI( applicationRoot )
	return __currentStyleName

def __resetStyleRegistryForTesting( cls ) :

	global __currentStyleName, __activeStyle
	__currentStyleName = "classic"
	__activeStyle = None

# Attach unified styling and registry methods directly to GafferUI.Style.
Style.styleSheet = __defaultStyleSheet
Style.palette = __defaultPalette
Style.apply = __defaultApply
Style.activate = __defaultActivate
Style.deactivate = __defaultDeactivate

Style.registerStyle = classmethod( __registerStyle )
Style.deregisterStyle = classmethod( __deregisterStyle )
Style.registeredStyles = classmethod( __registeredStyleNames )
Style.registeredStyleLabels = classmethod( __registeredStyleLabels )
Style.styleDescription = classmethod( __styleDescription )
Style.currentStyleName = classmethod( __currentStyleNameFn )
Style.activeStyle = classmethod( __activeStyleFn )
Style.selectedStyleName = classmethod( __selectedStyleName )
Style.applyStyle = classmethod( __applyStyle )
Style._resetRegistryForTesting = classmethod( __resetStyleRegistryForTesting )

# Register built-in styles. "classic" preserves Gaffer's traditional appearance;
# "dark" and "light" provide cohesive out-of-the-box studio themes built from
# the simplified derived stylesheet.
Style.registerStyle(
	"classic",
	"Classic",
	StandardStyle,
	description = "Traditional Gaffer appearance.",
)
Style.registerStyle(
	"dark",
	"Dark",
	"GafferUI._BuiltInStyles.DarkStyle",
	description = "Neutral low-chroma dark studio style with clean surfaces, dot-grid graph, two-line node cards, and azure highlights.",
)
Style.registerStyle(
	"light",
	"Light",
	"GafferUI._BuiltInStyles.LightStyle",
	description = "Neutral daylight studio style derived from the same simplified palette and graph typography.",
)
