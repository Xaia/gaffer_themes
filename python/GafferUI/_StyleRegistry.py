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

import IECore

from . import _GafferUI
from . import _StyleSheet

Style = _GafferUI.Style
StandardStyle = _GafferUI.StandardStyle

__registeredStyles = {}
__currentStyleName = "classic"
__activeStyle = None
__applied = False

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

def __applyStyle( cls, name = None, applicationRoot = None ) :

	global __currentStyleName, __activeStyle, __applied

	requested = __resolveAlias( name ) if name is not None else cls.selectedStyleName( applicationRoot )
	if requested not in __registeredStyles :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Style",
			"Unknown style \"{}\"; falling back to \"classic\"".format( requested ),
		)
		requested = "classic"

	if __applied :
		if requested != __currentStyleName :
			IECore.msg(
				IECore.Msg.Level.Warning,
				"GafferUI.Style",
				"Style \"{}\" is already applied; ignoring request for \"{}\" (restart required)".format( __currentStyleName, requested ),
			)
		return __currentStyleName

	__applied = True

	if requested == "classic" :
		__currentStyleName = "classic"
		__activeStyle = None
		_StyleSheet._reset()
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
		return __currentStyleName

	if not isinstance( style, Style ) :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Style",
			"Style \"{}\" creator did not return a GafferUI.Style instance; falling back to \"classic\"".format( requested ),
		)
		__currentStyleName = "classic"
		__activeStyle = None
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

	return __currentStyleName

def __resetStyleRegistryForTesting( cls ) :

	global __currentStyleName, __activeStyle, __applied
	__currentStyleName = "classic"
	__activeStyle = None
	__applied = False

# Attach unified styling and registry methods directly to GafferUI.Style.
Style.styleSheet = __defaultStyleSheet
Style.palette = __defaultPalette
Style.apply = __defaultApply
Style.activate = __defaultActivate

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
