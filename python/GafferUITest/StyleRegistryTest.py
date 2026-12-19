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
import unittest

import IECore

import Gaffer
import GafferUI
import GafferUITest

class StyleRegistryTest( GafferUITest.TestCase ) :

	def setUp( self ) :

		GafferUITest.TestCase.setUp( self )

		self.__initialStyles = set( GafferUI.Style.registeredStyles() )
		self.__initialDefaultStyle = GafferUI.Style.getDefaultStyle()
		self.__savedEnvStyle = os.environ.pop( "GAFFER_UI_STYLE", None )
		self.__savedEnvTheme = os.environ.pop( "GAFFER_UI_THEME", None )
		GafferUI.Style._resetRegistryForTesting()

	def tearDown( self ) :

		for name in list( GafferUI.Style.registeredStyles() ) :
			if name not in self.__initialStyles :
				GafferUI.Style.deregisterStyle( name )

		GafferUI.Style._resetRegistryForTesting()
		GafferUI.Style.setDefaultStyle( self.__initialDefaultStyle )
		GafferUI._StyleSheet._reset()

		os.environ.pop( "GAFFER_UI_STYLE", None )
		os.environ.pop( "GAFFER_UI_THEME", None )
		if self.__savedEnvStyle is not None :
			os.environ["GAFFER_UI_STYLE"] = self.__savedEnvStyle
		if self.__savedEnvTheme is not None :
			os.environ["GAFFER_UI_THEME"] = self.__savedEnvTheme

		GafferUITest.TestCase.tearDown( self )

	def __makeApplicationRoot( self, styleName = "classic" ) :

		root = Gaffer.ApplicationRoot()
		root["preferences"]["ui"] = Gaffer.Plug()
		root["preferences"]["ui"]["style"] = Gaffer.StringPlug( defaultValue = "classic" )
		root["preferences"]["ui"]["style"].setValue( styleName )
		return root

	def testBuiltInStylesRegistered( self ) :

		names = GafferUI.Style.registeredStyles()
		labels = GafferUI.Style.registeredStyleLabels()
		self.assertIn( "classic", names )
		self.assertIn( "dark", names )
		self.assertIn( "light", names )
		self.assertEqual( names[0], "classic" )
		self.assertEqual( labels[0], "Classic" )

	def testRegisterAndDeregister( self ) :

		with self.assertRaises( ValueError ) :
			GafferUI.Style.deregisterStyle( "classic" )
		with self.assertRaises( ValueError ) :
			GafferUI.Style.registerStyle( "", "Empty", GafferUI.StandardStyle )
		with self.assertRaises( TypeError ) :
			GafferUI.Style.registerStyle( "__test_alpha", "Alpha", 123 )

		GafferUI.Style.registerStyle( "__test_alpha", "Alpha", GafferUI.StandardStyle, description = "Test style." )
		self.assertIn( "__test_alpha", GafferUI.Style.registeredStyles() )
		self.assertIn( "Alpha", GafferUI.Style.registeredStyleLabels() )
		self.assertEqual( GafferUI.Style.styleDescription( "__test_alpha" ), "Test style." )

		GafferUI.Style.deregisterStyle( "__test_alpha" )
		self.assertNotIn( "__test_alpha", GafferUI.Style.registeredStyles() )

	def testEnvVarOverridesPreferenceAndSupportsAliases( self ) :

		root = self.__makeApplicationRoot( "light" )
		self.assertEqual( GafferUI.Style.selectedStyleName( root ), "light" )

		os.environ["GAFFER_UI_STYLE"] = "dark"
		self.assertEqual( GafferUI.Style.selectedStyleName( root ), "dark" )

		os.environ["GAFFER_UI_STYLE"] = "calm"
		self.assertEqual( GafferUI.Style.selectedStyleName( root ), "dark" )

		del os.environ["GAFFER_UI_STYLE"]
		os.environ["GAFFER_UI_THEME"] = "calm"
		self.assertEqual( GafferUI.Style.selectedStyleName( root ), "dark" )

	def testUnknownStyleFallsBackToClassic( self ) :

		with IECore.CapturingMessageHandler() as mh :
			result = GafferUI.Style.applyStyle( applicationRoot = self.__makeApplicationRoot( "nonexistent" ) )

		self.assertEqual( result, "classic" )
		self.assertEqual( GafferUI.Style.currentStyleName(), "classic" )
		self.assertTrue( any( "nonexistent" in m.message for m in mh.messages ) )

	def testCustomStyleProvidesArbitraryStyleSheetAndApplyHook( self ) :

		appliedWidgetIds = []
		activatedRoots = []

		class CustomStyle( GafferUI.StandardStyle ) :

			def styleSheet( self ) :
				return "/* custom-arbitrary-qss */ QWidget { color: #123456; }"

			def apply( self, widget ) :
				appliedWidgetIds.append( id( widget ) )
				GafferUI.Style.apply( self, widget )

			def activate( self, applicationRoot ) :
				activatedRoots.append( applicationRoot )

		GafferUI.Style.registerStyle( "__test_custom", "Custom", CustomStyle )

		root = self.__makeApplicationRoot( "__test_custom" )
		self.assertEqual( GafferUI.Style.applyStyle( applicationRoot = root ), "__test_custom" )
		self.assertEqual( GafferUI.Style.currentStyleName(), "__test_custom" )
		self.assertEqual( len( activatedRoots ), 1 )
		self.assertIs( activatedRoots[0], root )
		self.assertIn( "/* custom-arbitrary-qss */", GafferUI._StyleSheet._styleSheet )

		window = GafferUI.Window( "Custom Style Test" )
		self.assertIn( id( window ), appliedWidgetIds )
		self.assertIn( "/* custom-arbitrary-qss */", window._qtWidget().styleSheet() )
		del window

	def testLazyCreatorNotImportedUntilSelected( self ) :

		moduleName = "_gaffer_style_test_lazy_module"
		self.assertNotIn( moduleName, sys.modules )

		GafferUI.Style.registerStyle( "__test_lazy", "Lazy", moduleName + ".LazyStyle" )
		GafferUI.Style.applyStyle( applicationRoot = self.__makeApplicationRoot( "classic" ) )
		self.assertNotIn( moduleName, sys.modules )

	def testBuiltInDarkAndLightStyleSheets( self ) :

		from GafferUI import _BuiltInStyles

		dark = _BuiltInStyles.DarkStyle()
		light = _BuiltInStyles.LightStyle()

		self.assertIsInstance( dark, GafferUI.StandardStyle )
		self.assertIsInstance( light, GafferUI.StandardStyle )

		darkQss = dark.styleSheet()
		lightQss = light.styleSheet()

		self.assertNotIn( "$", darkQss )
		self.assertNotIn( "$", lightQss )
		self.assertIn( "#222326", darkQss )
		self.assertIn( "#f3f5f8", lightQss )
		self.assertIn( "qproperty-gafferTrackColor", darkQss )
		self.assertIn( "qproperty-gafferTrackColor", lightQss )

	def testLiveStyleSwitchingUpdatesOpenWindow( self ) :

		root = self.__makeApplicationRoot( "dark" )
		GafferUI.Style.applyStyle( name = "dark", applicationRoot = root )
		window = GafferUI.Window( "Live Switch Test" )
		self.assertIn( "#222326", window._qtWidget().styleSheet() )

		GafferUI.Style.applyStyle( name = "light", applicationRoot = root )
		self.assertEqual( GafferUI.Style.currentStyleName(), "light" )
		self.assertIn( "#f3f5f8", window._qtWidget().styleSheet() )

		GafferUI.Style.applyStyle( name = "classic", applicationRoot = root )
		self.assertEqual( GafferUI.Style.currentStyleName(), "classic" )
		self.assertNotIn( "#f3f5f8", window._qtWidget().styleSheet() )
		self.assertNotIn( "#222326", window._qtWidget().styleSheet() )
		del window

if __name__ == "__main__" :
	unittest.main()
