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

	def testNoUnsubstitutedPlaceholders( self ) :

		self.assertNotIn( "$", GafferUI._StyleSheet._styleSheet )

	def testCorePaletteDerivation( self ) :

		self.assertEqual( len( GafferUI._StyleSheet._classicPalette ), 12 )
		derived = GafferUI._StyleSheet._deriveColors( GafferUI._StyleSheet._classicPalette )

		self.assertEqual( derived["background"], ( 66, 66, 66 ) )
		self.assertEqual( derived["backgroundDarker"], ( 35, 35, 35 ) )
		self.assertEqual( derived["backgroundLight"], ( 96, 96, 96 ) )
		self.assertEqual( derived["brightColor"], ( 119, 156, 189 ) )
		self.assertEqual( derived["foreground"], ( 224, 224, 224 ) )
		self.assertEqual( derived["foregroundFaded"], ( 163, 163, 163 ) )

		# Verify Light-mode polarity adapts translucent tints automatically.
		lightDerived = GafferUI._StyleSheet._deriveColors(
			{
				"background" : ( 243, 245, 248 ),
				"surface" : ( 223, 227, 232 ),
				"control" : ( 255, 255, 255 ),
				"foreground" : ( 28, 31, 36 ),
			}
		)
		self.assertEqual( lightDerived["tintLighter"][:3], ( 0, 0, 0 ) )
		self.assertEqual( derived["tintLighter"][:3], ( 255, 255, 255 ) )

	def testStyleColorSupportsRGBAndRGBA( self ) :

		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColor" ), QtGui.QColor.fromRgb( 119, 156, 189 ) )
		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColorTransparent" ), QtGui.QColor.fromRgb( 119, 156, 189, 100 ) )

	def testSetActiveStyleSheetUpdatesInPlaceAndResets( self ) :

		self.addCleanup( GafferUI._StyleSheet._reset )

		defaultSheet = GafferUI._StyleSheet._styleSheet
		colorsRef = GafferUI._StyleSheet._styleColors
		substitutionsRef = GafferUI._StyleSheet.substitutions

		customSheet = "QWidget { color: rgb(90, 162, 240); }"
		GafferUI._StyleSheet._setActiveStyleSheet(
			customSheet,
			palette = { "accent" : ( 90, 162, 240 ) },
		)

		self.assertIs( GafferUI._StyleSheet._styleColors, colorsRef )
		self.assertIs( GafferUI._StyleSheet.substitutions, substitutionsRef )
		self.assertEqual( GafferUI._StyleSheet._styleSheet, customSheet )
		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColor" ), QtGui.QColor.fromRgb( 90, 162, 240 ) )

		GafferUI._StyleSheet._reset()
		self.assertEqual( GafferUI._StyleSheet._styleSheet, defaultSheet )
		self.assertEqual( GafferUI._StyleSheet.styleColor( "brightColor" ), QtGui.QColor.fromRgb( 119, 156, 189 ) )

	def testSliderStyledViaQtProperties( self ) :

		# Slider & Timeline should not require private slider tokens in _StyleSheet.
		self.assertNotIn( "sliderTrackColor", GafferUI._StyleSheet._styleColors )
		self.assertNotIn( "timelinePlayheadColor", GafferUI._StyleSheet._styleColors )

		slider = GafferUI.Slider( 0.5 )
		# Stock default is transparent track (classic tick mode)
		self.assertEqual( slider._qtWidget().gafferTrackColor.alpha(), 0 )

		slider._qtWidget().setStyleSheet(
			'*[gafferClasses~="GafferUI.Slider"] { qproperty-gafferTrackColor: #17181a; qproperty-gafferFillColor: #5aa2f0; }'
		)
		slider._qtWidget().ensurePolished()
		self.assertEqual( slider._qtWidget().gafferTrackColor, QtGui.QColor( "#17181a" ) )
		self.assertEqual( slider._qtWidget().gafferFillColor, QtGui.QColor( "#5aa2f0" ) )

if __name__ == "__main__" :
	unittest.main()
