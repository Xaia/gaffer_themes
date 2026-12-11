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

import GafferUI

API_VERSION = 1

class StyleSheet :

	def __init__( self, colors = None, variables = None, extraStyleSheet = None ) :

		self.colors = colors
		self.variables = variables
		self.extraStyleSheet = extraStyleSheet

class Theme :

	name = ""
	label = ""
	description = ""
	apiVersion = API_VERSION

	def styleSheet( self ) :

		return None

	def configureStyle( self, style ) :

		pass

	def registerMetadata( self ) :

		pass

	def activate( self, applicationRoot ) :

		pass

__registeredThemes = {}
__current = "default"
__applied = False

def register( name, label, factory, description = "" ) :

	if not isinstance( name, str ) or not name :
		raise ValueError( "Theme name must be a non-empty string" )
	if name == "default" :
		raise ValueError( "Theme name \"default\" is reserved" )
	if not isinstance( label, str ) or not label :
		raise ValueError( "Theme label must be a non-empty string" )
	if not ( isinstance( factory, str ) or callable( factory ) ) :
		raise TypeError( "Theme factory must be a dotted class path string or callable" )

	__registeredThemes[name] = {
		"label" : label,
		"factory" : factory,
		"description" : description,
	}

def deregister( name ) :

	__registeredThemes.pop( name, None )

def registeredNames() :

	return ( "default", ) + tuple( __registeredThemes.keys() )

def registeredLabels() :

	return ( "Default", ) + tuple( entry["label"] for entry in __registeredThemes.values() )

def description( name ) :

	if name == "default" :
		return "Stock Gaffer appearance."
	entry = __registeredThemes.get( name )
	return entry["description"] if entry is not None else ""

def current() :

	return __current

def selectedThemeName( applicationRoot = None ) :

	envName = os.environ.get( "GAFFER_UI_THEME", "" ).strip()
	if envName :
		requested = envName
	elif (
		applicationRoot is not None
		and "preferences" in applicationRoot
		and "ui" in applicationRoot["preferences"]
		and "theme" in applicationRoot["preferences"]["ui"]
	) :
		requested = applicationRoot["preferences"]["ui"]["theme"].getValue().strip() or "default"
	else :
		requested = "default"

	if requested != "default" and requested not in __registeredThemes :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Themes",
			"Unknown theme \"{}\"; falling back to \"default\"".format( requested ),
		)
		return "default"

	return requested

def __instantiate( name ) :

	factory = __registeredThemes[name]["factory"]
	if isinstance( factory, str ) :
		if "." not in factory :
			raise ValueError( "Theme factory path \"{}\" must include a module name".format( factory ) )
		moduleName, attrName = factory.rsplit( ".", 1 )
		module = importlib.import_module( moduleName )
		factory = getattr( module, attrName )

	return factory()

def applyCurrent( applicationRoot = None ) :

	global __current, __applied

	requested = selectedThemeName( applicationRoot )

	if __applied :
		if requested != __current :
			IECore.msg(
				IECore.Msg.Level.Warning,
				"GafferUI.Themes",
				"Theme \"{}\" is already applied; ignoring request for \"{}\" (restart required)".format( __current, requested ),
			)
		return __current

	__applied = True

	if requested == "default" :
		__current = "default"
		return __current

	try :
		theme = __instantiate( requested )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Themes",
			"Failed to load theme \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)
		__current = "default"
		return __current

	if not isinstance( theme, Theme ) :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Themes",
			"Theme \"{}\" does not inherit from GafferUI.Theme; falling back to \"default\"".format( requested ),
		)
		__current = "default"
		return __current

	themeApiVersion = getattr( theme, "apiVersion", None )
	if themeApiVersion != API_VERSION :
		IECore.msg(
			IECore.Msg.Level.Warning,
			"GafferUI.Themes",
			"Theme \"{}\" requires API version {} (current is {}); falling back to \"default\"".format(
				requested, themeApiVersion, API_VERSION
			),
		)
		__current = "default"
		return __current

	try :
		sheet = theme.styleSheet()
		if sheet is not None :
			GafferUI._StyleSheet.override(
				colors = sheet.colors,
				variables = sheet.variables,
				extraStyleSheet = sheet.extraStyleSheet,
			)
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Themes",
			"Error applying styleSheet() for theme \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	try :
		style = GafferUI.Style.getDefaultStyle()
		if style is not None :
			theme.configureStyle( style )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Themes",
			"Error applying configureStyle() for theme \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	try :
		theme.registerMetadata()
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Themes",
			"Error applying registerMetadata() for theme \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	try :
		theme.activate( applicationRoot )
	except Exception :
		IECore.msg(
			IECore.Msg.Level.Error,
			"GafferUI.Themes",
			"Error applying activate() for theme \"{}\":\n{}".format( requested, traceback.format_exc() ),
		)

	__current = requested
	return __current

def _resetForTesting() :

	global __current, __applied
	__current = "default"
	__applied = False
