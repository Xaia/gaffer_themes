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

import unittest

from PySide6 import QtGui

import GafferUI
import GafferUITest

class StyleSheetTest( GafferUITest.TestCase ) :

	def testAllTokensSubstituted( self ) :

		self.assertNotIn( "$", GafferUI._StyleSheet._styleSheet )

	def testStyleColorsValid( self ) :

		for key, value in GafferUI._StyleSheet._styleColors.items() :
			self.assertIn( len( value ), ( 3, 4 ), msg = key )
			for channel in value :
				self.assertIsInstance( channel, int, msg = key )
				self.assertGreaterEqual( channel, 0, msg = key )
				self.assertLessEqual( channel, 255, msg = key )
			self.assertIn( key, GafferUI._StyleSheet.substitutions )

	def testThemeVariablesValid( self ) :

		for key, value in GafferUI._StyleSheet._themeVariables.items() :
			self.assertIsInstance( value, str, msg = key )
			self.assertEqual( GafferUI._StyleSheet.substitutions[key], value )

	def testDefaultTokens( self ) :

		expectedColors = {
			"borderColor" : ( 85, 85, 85 ),
			"foregroundHighlighted" : ( 176, 216, 251 ),
			"brightColorForeground" : ( 255, 255, 255 ),
			"diffA" : ( 181, 30, 0, 80 ),
			"diffB" : ( 34, 159, 0, 80 ),
			"diffAB" : ( 170, 170, 170, 60 ),
			"diffOther" : ( 70, 184, 255, 25 ),
			"overlayBackground" : ( 42, 42, 42, 240 ),
			"overlayBorderColor" : ( 30, 30, 30, 240 ),
			"menuBarButtonBorder" : ( 70, 70, 70 ),
			"menuBarButtonHighlight" : ( 108, 108, 108 ),
			"menuBarButtonBackground" : ( 91, 91, 91 ),
			"menuBarButtonLowlight" : ( 81, 81, 81 ),
			"editScopeButtonBorder" : ( 46, 75, 107 ),
			"editScopeButtonBorderHighlight" : ( 75, 113, 155 ),
			"editScopeButtonHighlight" : ( 69, 113, 161 ),
			"editScopeButtonBackground" : ( 48, 99, 153 ),
			"editScopeButtonLowlight" : ( 54, 88, 125 ),
		}
		for key, expected in expectedColors.items() :
			self.assertEqual( GafferUI._StyleSheet._styleColors[key], expected )

		self.assertEqual( GafferUI._StyleSheet._themeVariables["font"], "10px" )
		self.assertEqual( GafferUI._StyleSheet._themeVariables["monospaceFontSize"], "11px" )

	def testDefaultUnchanged( self ) :

		self.assertEqual( GafferUI._StyleSheet._styleColors["brightColor"], ( 119, 156, 189 ) )
		self.assertEqual( GafferUI._StyleSheet._themeVariables["roundedCornerRadius"], "6px" )
		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColor" ), QtGui.QColor.fromRgb( 119, 156, 189 ) )
		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColorTransparent" ), QtGui.QColor.fromRgb( 119, 156, 189, 100 ) )
		self.assertIn( "rgb(119, 156, 189)", GafferUI._StyleSheet._styleSheet )

	def testOverrideColors( self ) :

		self.addCleanup( GafferUI._StyleSheet.reset )

		colorsRef = GafferUI._StyleSheet._styleColors
		substitutionsRef = GafferUI._StyleSheet.substitutions

		GafferUI._StyleSheet.override( colors = { "brightColor" : ( 90, 162, 240 ) } )

		# Must update module dicts in place so existing `from ._StyleSheet import _styleColors`
		# references observe the override.
		self.assertIs( GafferUI._StyleSheet._styleColors, colorsRef )
		self.assertIs( GafferUI._StyleSheet.substitutions, substitutionsRef )
		self.assertEqual( colorsRef["brightColor"], ( 90, 162, 240 ) )
		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColor" ), QtGui.QColor.fromRgb( 90, 162, 240 ) )
		self.assertIn( "rgb(90, 162, 240)", GafferUI._StyleSheet._styleSheet )
		self.assertNotIn( "rgb(119, 156, 189)", GafferUI._StyleSheet._styleSheet )

		window = GafferUI.Window()
		self.assertIn( "rgb(90, 162, 240)", window._qtWidget().styleSheet() )

	def testOverrideVariables( self ) :

		self.addCleanup( GafferUI._StyleSheet.reset )

		variablesRef = GafferUI._StyleSheet._themeVariables

		GafferUI._StyleSheet.override( variables = { "roundedCornerRadius" : "8px" } )

		self.assertIs( GafferUI._StyleSheet._themeVariables, variablesRef )
		self.assertEqual( variablesRef["roundedCornerRadius"], "8px" )
		self.assertIn( "border-radius: 8px;", GafferUI._StyleSheet._styleSheet )

		window = GafferUI.Window()
		self.assertIn( "border-radius: 8px;", window._qtWidget().styleSheet() )

	def testReset( self ) :

		defaultSheet = GafferUI._StyleSheet._styleSheet
		defaultBright = GafferUI._StyleSheet._styleColors["brightColor"]
		colorsRef = GafferUI._StyleSheet._styleColors
		variablesRef = GafferUI._StyleSheet._themeVariables

		GafferUI._StyleSheet.override(
			colors = { "brightColor" : ( 10, 20, 30 ) },
			variables = { "roundedCornerRadius" : "9px" },
		)
		self.assertNotEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )

		GafferUI._StyleSheet.reset()

		self.assertIs( GafferUI._StyleSheet._styleColors, colorsRef )
		self.assertIs( GafferUI._StyleSheet._themeVariables, variablesRef )
		self.assertEqual( GafferUI._StyleSheet._styleColors["brightColor"], defaultBright )
		self.assertEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )

	def testInvalidOverrideDoesNotMutate( self ) :

		defaultSheet = GafferUI._StyleSheet._styleSheet

		with self.assertRaises( ValueError ) :
			GafferUI._StyleSheet.override(
				colors = {
					"brightColor" : ( 90, 162, 240 ),
					"foreground" : ( 1, 2 ),
				}
			)

		self.assertEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )
		self.assertEqual( GafferUI._StyleSheet._styleColors["brightColor"], ( 119, 156, 189 ) )

		with self.assertRaises( ValueError ) :
			GafferUI._StyleSheet.override( variables = { "roundedCornerRadius" : 8 } )

		with self.assertRaises( ValueError ) :
			GafferUI._StyleSheet.override( extraStyleSheet = 123 )

		self.assertEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )

	def testOverrideExtraStyleSheet( self ) :

		self.addCleanup( GafferUI._StyleSheet.reset )

		defaultSheet = GafferUI._StyleSheet._styleSheet
		GafferUI._StyleSheet.override(
			colors = { "brightColor" : ( 90, 162, 240 ) },
			extraStyleSheet = "QTabBar::tab:selected { border-bottom: 2px solid $brightColor; }",
		)

		self.assertIn( "border-bottom: 2px solid rgb(90, 162, 240);", GafferUI._StyleSheet._styleSheet )

		GafferUI._StyleSheet.reset()
		self.assertEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )
		self.assertNotIn( "border-bottom: 2px solid", GafferUI._StyleSheet._styleSheet )

if __name__ == "__main__" :
	unittest.main()
