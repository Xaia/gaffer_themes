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

class CalmTheme( GafferUI.Theme ) :

	name = "calm"
	label = "Calm"
	description = "Neutral low-chroma graphite UI with azure selection ring, monochrome node glyphs, typed port shapes and weighted grey wires."
	apiVersion = 1

	def styleSheet( self ) :

		# Graphite tonal surfaces with v3 calm chrome overrides:
		# - Single azure accent (#5aa2f0) with dark text on accent fills (#0b1220)
		# - Error red (#f2605a), warning amber (#e9a23b)
		# - Neutral animated fields (#383a40) instead of green
		# - Calm glass overlays and tonal toolbar buttons
		colors = {
			"backgroundDarkest" : ( 17, 18, 20 ),
			"backgroundDarker" : ( 23, 24, 26 ),

			"backgroundDark" : ( 28, 29, 32 ),
			"backgroundDarkTransparent" : ( 28, 29, 32, 100 ),
			"backgroundDarkHighlight" : ( 39, 40, 43 ),

			"backgroundLowlight" : ( 30, 31, 33 ),
			"backgroundMidLowlight" : ( 32, 33, 36 ),
			"background" : ( 34, 35, 38 ),
			"backgroundAlt" : ( 31, 32, 35 ),
			"backgroundHighlight" : ( 45, 46, 49 ),

			"backgroundRaisedLowlight" : ( 36, 37, 40 ),
			"backgroundRaised" : ( 41, 42, 46 ),
			"backgroundRaisedAlt" : ( 38, 39, 43 ),
			"backgroundRaisedHighlight" : ( 52, 53, 56 ),

			"valueEditorBackgroundReadOnly" : ( 42, 43, 46 ),

			"backgroundLightLowlight" : ( 43, 45, 48 ),
			"backgroundLight" : ( 49, 51, 55 ),
			"backgroundLightHighlight" : ( 59, 61, 65 ),

			"backgroundLighter" : ( 74, 77, 83 ),

			"brightColor" : ( 90, 162, 240 ),
			"brightColorTransparent" : ( 90, 162, 240, 100 ),
			"brightColorForeground" : ( 11, 18, 32 ),

			"foreground" : ( 228, 230, 233 ),
			"foregroundFaded" : ( 162, 166, 173 ),
			"foregroundHighlighted" : ( 122, 181, 244 ),

			"borderColor" : ( 46, 48, 52 ),

			"errorColor" : ( 242, 96, 90 ),
			"animatedColor" : ( 56, 58, 64 ),

			"foregroundError" : ( 242, 96, 90 ),
			"foregroundWarning" : ( 233, 162, 59 ),
			"foregroundInfo" : ( 127, 179, 255 ),
			"foregroundDebug" : ( 162, 166, 173 ),

			"tintLighterSubtle" : ( 255, 255, 255, 10 ),
			"tintLighter" : ( 255, 255, 255, 18 ),
			"tintLighterStrong" : ( 255, 255, 255, 36 ),
			"tintLighterStronger" : ( 255, 255, 255, 92 ),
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

			"overlayBackground" : ( 24, 25, 29, 232 ),
			"overlayBorderColor" : ( 46, 48, 52, 240 ),

			"menuBarButtonBorder" : ( 46, 48, 52 ),
			"menuBarButtonHighlight" : ( 56, 58, 64 ),
			"menuBarButtonBackground" : ( 45, 47, 52 ),
			"menuBarButtonLowlight" : ( 39, 41, 45 ),

			"editScopeButtonBorder" : ( 46, 68, 96 ),
			"editScopeButtonBorderHighlight" : ( 68, 102, 142 ),
			"editScopeButtonHighlight" : ( 52, 82, 118 ),
			"editScopeButtonBackground" : ( 38, 64, 96 ),
			"editScopeButtonLowlight" : ( 34, 56, 84 ),
		}

		variables = {
			"roundedCornerRadius" : "6px",
			"widgetCornerRadius" : "4px",
			"controlCornerRadius" : "3px",
			"toolOverlayInset" : "44px",
			"font" : "11px",
			"monospaceFontFamily" : '"JetBrains Mono", "Menlo", "SFMono-Regular", "Consolas", "Liberation Mono", monospace',
			"monospaceFontSize" : "11px",
		}

		return GafferUI.Themes.StyleSheet( colors = colors, variables = variables )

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
		}

		for tokenName, hexValue in coreColors.items() :
			if hasattr( Color, tokenName ) :
				style.setColor( getattr( Color, tokenName ), _rgb( hexValue ) )

		if hasattr( style, "setNodeHighlightMode" ) :
			style.setNodeHighlightMode( GafferUI.StandardStyle.NodeHighlightMode.Ring )
			style.setNodeRingWidth( 2.0 )
			style.setNodeRingOffset( 4.0 )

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

		# 2. Neutral backdrops and uniform neutral port colour
		Gaffer.Metadata.registerValue( Gaffer.Backdrop, "nodeGadget:color", _rgb( "#222428" ) )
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
				Gaffer.Metadata.registerValue( target, "iconScale", 0.75 )
			except ( ImportError, AttributeError ) :
				pass
