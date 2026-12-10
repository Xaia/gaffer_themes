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

if __name__ == "__main__" :
	unittest.main()
