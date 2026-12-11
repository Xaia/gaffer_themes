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

import os
import sys
import types
import unittest

import IECore

import Gaffer
import GafferUI
import GafferUITest

class ThemesTest( GafferUITest.TestCase ) :

	__testNames = (
		"__test_alpha",
		"__test_beta",
		"__test_lazy",
		"__test_bad_api",
		"__test_raising",
	)

	def setUp( self ) :

		GafferUITest.TestCase.setUp( self )

		self.__originalEnv = os.environ.get( "GAFFER_UI_THEME" )
		os.environ.pop( "GAFFER_UI_THEME", None )
		GafferUI.Themes._resetForTesting()

	def tearDown( self ) :

		for name in self.__testNames :
			GafferUI.Themes.deregister( name )

		GafferUI.Themes._resetForTesting()
		GafferUI._StyleSheet.reset()

		if self.__originalEnv is None :
			os.environ.pop( "GAFFER_UI_THEME", None )
		else :
			os.environ["GAFFER_UI_THEME"] = self.__originalEnv

		GafferUITest.TestCase.tearDown( self )

	def __makeApplicationRoot( self, themeName = "default" ) :

		root = Gaffer.ApplicationRoot()
		root["preferences"]["ui"] = Gaffer.Plug()
		root["preferences"]["ui"]["theme"] = Gaffer.StringPlug( defaultValue = "default" )
		root["preferences"]["ui"]["theme"].setValue( themeName )
		return root

	def testDefaultIsNoOp( self ) :

		defaultSheet = GafferUI._StyleSheet._styleSheet
		defaultStyle = GafferUI.Style.getDefaultStyle()
		defaultRaised = defaultStyle.getColor( GafferUI.StandardStyle.Color.RaisedColor )

		applied = GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "default" ) )

		self.assertEqual( applied, "default" )
		self.assertEqual( GafferUI.Themes.current(), "default" )
		self.assertEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )
		self.assertEqual( defaultStyle.getColor( GafferUI.StandardStyle.Color.RaisedColor ), defaultRaised )

	def testRegisterAndDeregister( self ) :

		self.assertEqual( GafferUI.Themes.registeredNames()[0], "default" )
		self.assertEqual( GafferUI.Themes.registeredLabels()[0], "Default" )

		with self.assertRaises( ValueError ) :
			GafferUI.Themes.register( "default", "Default", GafferUI.Theme )
		with self.assertRaises( ValueError ) :
			GafferUI.Themes.register( "", "Empty", GafferUI.Theme )
		with self.assertRaises( TypeError ) :
			GafferUI.Themes.register( "__test_alpha", "Alpha", 123 )

		GafferUI.Themes.register( "__test_alpha", "Alpha", GafferUI.Theme, description = "Alpha theme" )
		self.assertIn( "__test_alpha", GafferUI.Themes.registeredNames() )
		self.assertIn( "Alpha", GafferUI.Themes.registeredLabels() )
		self.assertEqual( GafferUI.Themes.description( "__test_alpha" ), "Alpha theme" )

		GafferUI.Themes.deregister( "__test_alpha" )
		self.assertNotIn( "__test_alpha", GafferUI.Themes.registeredNames() )

	def testLazyImport( self ) :

		moduleName = "_gaffer_themes_test_lazy_module"
		sys.modules.pop( moduleName, None )
		self.addCleanup( sys.modules.pop, moduleName, None )

		GafferUI.Themes.register( "__test_lazy", "Lazy", moduleName + ".LazyTheme" )
		self.assertNotIn( moduleName, sys.modules )

		# Registering another theme and applying default must not import the lazy module.
		GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "default" ) )
		self.assertNotIn( moduleName, sys.modules )

		# Now provide the module and verify selection imports and applies it.
		mod = types.ModuleType( moduleName )
		loaded = []

		class LazyTheme( GafferUI.Theme ) :

			def activate( self, applicationRoot ) :
				loaded.append( applicationRoot )

		mod.LazyTheme = LazyTheme
		sys.modules[moduleName] = mod

		GafferUI.Themes._resetForTesting()
		root = self.__makeApplicationRoot( "__test_lazy" )
		self.assertEqual( GafferUI.Themes.applyCurrent( root ), "__test_lazy" )
		self.assertEqual( len( loaded ), 1 )

	def testPrecedenceEnvVarOverPreference( self ) :

		GafferUI.Themes.register( "__test_alpha", "Alpha", GafferUI.Theme )
		GafferUI.Themes.register( "__test_beta", "Beta", GafferUI.Theme )

		root = self.__makeApplicationRoot( "__test_alpha" )
		self.assertEqual( GafferUI.Themes.selectedThemeName( root ), "__test_alpha" )

		os.environ["GAFFER_UI_THEME"] = "__test_beta"
		self.assertEqual( GafferUI.Themes.selectedThemeName( root ), "__test_beta" )

	def testUnknownThemeFallsBackWithWarning( self ) :

		with IECore.CapturingMessageHandler() as mh :
			result = GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "__nonexistent_theme" ) )

		self.assertEqual( result, "default" )
		self.assertEqual( GafferUI.Themes.current(), "default" )
		self.assertTrue( any( m.level == IECore.Msg.Level.Warning and "__nonexistent_theme" in m.message for m in mh.messages ) )

	def testApiVersionMismatchSkipped( self ) :

		class FutureTheme( GafferUI.Theme ) :
			apiVersion = GafferUI.Themes.API_VERSION + 1

		GafferUI.Themes.register( "__test_bad_api", "Future", FutureTheme )

		with IECore.CapturingMessageHandler() as mh :
			result = GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "__test_bad_api" ) )

		self.assertEqual( result, "default" )
		self.assertEqual( GafferUI.Themes.current(), "default" )
		self.assertTrue( any( m.level == IECore.Msg.Level.Warning and "API version" in m.message for m in mh.messages ) )

	def testHookExceptionDoesNotAbort( self ) :

		calls = []

		class BrokenTheme( GafferUI.Theme ) :

			def styleSheet( self ) :
				calls.append( "styleSheet" )
				raise RuntimeError( "broken styleSheet" )

			def configureStyle( self, style ) :
				calls.append( "configureStyle" )
				raise RuntimeError( "broken configureStyle" )

			def registerMetadata( self ) :
				calls.append( "registerMetadata" )
				raise RuntimeError( "broken registerMetadata" )

			def activate( self, applicationRoot ) :
				calls.append( "activate" )
				raise RuntimeError( "broken activate" )

		GafferUI.Themes.register( "__test_raising", "Broken", BrokenTheme )

		with IECore.CapturingMessageHandler() as mh :
			result = GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "__test_raising" ) )

		self.assertEqual( result, "__test_raising" )
		self.assertEqual( calls, [ "styleSheet", "configureStyle", "registerMetadata", "activate" ] )
		errors = [ m for m in mh.messages if m.level == IECore.Msg.Level.Error ]
		self.assertEqual( len( errors ), 4 )

	def testApplyOrderAndSecondCallIgnored( self ) :

		calls = []

		class RecordingTheme( GafferUI.Theme ) :

			def styleSheet( self ) :
				calls.append( "styleSheet" )
				return GafferUI.Themes.StyleSheet(
					colors = { "brightColor" : ( 90, 162, 240 ) },
					extraStyleSheet = "/* test-extra */ QTabBar::tab:selected { border-bottom: 2px solid $brightColor; }",
				)

			def configureStyle( self, style ) :
				calls.append( "configureStyle" )

			def registerMetadata( self ) :
				calls.append( "registerMetadata" )

			def activate( self, applicationRoot ) :
				calls.append( "activate" )

		GafferUI.Themes.register( "__test_alpha", "Alpha", RecordingTheme )
		GafferUI.Themes.register( "__test_beta", "Beta", GafferUI.Theme )

		self.assertEqual( GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "__test_alpha" ) ), "__test_alpha" )
		self.assertEqual( calls, [ "styleSheet", "configureStyle", "registerMetadata", "activate" ] )
		self.assertIn( "rgb(90, 162, 240)", GafferUI._StyleSheet._styleSheet )
		self.assertIn( "/* test-extra */", GafferUI._StyleSheet._styleSheet )

		with IECore.CapturingMessageHandler() as mh :
			self.assertEqual( GafferUI.Themes.applyCurrent( self.__makeApplicationRoot( "__test_beta" ) ), "__test_alpha" )
		self.assertTrue( any( m.level == IECore.Msg.Level.Warning and "already applied" in m.message for m in mh.messages ) )

if __name__ == "__main__" :
	unittest.main()
