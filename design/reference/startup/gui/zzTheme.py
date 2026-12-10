##########################################################################
# Gaffer UI theme loader - PROTOTYPE (no Gaffer source changes needed)
#
# Install:  copy to ~/gaffer/startup/gui/zzTheme.py
#           export GAFFER_THEME=/path/to/gaffer-themes/tokens/graphite.json
# The "zz" prefix makes it run after Gaffer's own startup/gui/graphEditor.py,
# so the metadata registered here wins.
#
# What it does (all pure Python, verified against GafferHQ/gaffer @ 3cce433):
#   1. Rebuilds the Qt stylesheet from GafferUI/_StyleSheet.py with the
#      theme's _styleColors/_themeVariables, plus a handful of template
#      fixes (fonts, text-on-accent), and swaps it into GafferUI.Widget.
#      Widget._setStyleSheet() reads the module global at call time, and is
#      called when each Window/Menu/GL overlay is constructed, so this must
#      run before the first ScriptWindow exists (startup/gui does).
#   2. Sets StandardStyle colours + GL fonts (graph editor / viewer gadgets).
#   3. Registers nodeGadget:color / nodule:color / connectionGadget:color.
#
# What it can NOT do (needs C++): graph/viewer background (ViewportGadget
# glClearColor 0.26 is hardcoded), selection ring instead of fill, wire
# width, focus-frame colour, disabled-state blend target.
##########################################################################

import os
import sys
import json

import imath

import IECore
import Gaffer
import GafferUI

__path = os.environ.get( "GAFFER_THEME", "" )

def __rgb( v ) :
	return tuple( int( x ) for x in v )

def __rebuildStyleSheet( theme ) :

	import GafferUI._StyleSheet as styleSheetModule

	colors = { k : __rgb( v ) for k, v in theme["gaffer"]["_StyleSheet._styleColors"].items() }
	colors.update( { k : __rgb( v ) for k, v in theme["gaffer"]["_StyleSheet._styleColors.newKeys"].items() } )
	variables = dict( theme["gaffer"]["_StyleSheet._themeVariables"] )
	# QSS font-family takes a single family : use the primary one.
	variables["fontFamily"] = '"{}"'.format( theme["typography"]["uiFamily"] )

	with open( styleSheetModule.__file__ ) as f :
		source = f.read()

	# Inject the theme values just before Gaffer builds `substitutions`.
	marker = "substitutions = {}\n"
	if marker not in source :
		IECore.msg( IECore.Msg.Level.Warning, "zzTheme", "_StyleSheet.py layout changed; theme not applied" )
		return
	source = source.replace( marker, "_styleColors.update( __themeColors__ )\n_themeVariables.update( __themeVariables__ )\n" + marker, 1 )

	# Template fixes : tokenised fonts, readable text on accent fills.
	source = source.replace( "font: 10px;", "font-size: $fontSize;\n\t\tfont-family: $fontFamily;" )
	# Both `color: white` rules sit on a $brightColor fill (menu highlight, pressed button).
	source = source.replace( "color: white;", "color: $brightColorForeground;" )
	source = source.replace( "QTreeView::item:selected {\n\t\tbackground-color: $brightColor;", "QTreeView::item:selected {\n\t\tcolor: $foreground;\n\t\tbackground-color: $selectionBackground;" )
	source = source.replace( "border: 1px solid #555555;", "border: 1px solid $borderColor;" )

	namespace = { "__name__" : "GafferUI._StyleSheetThemed", "__themeColors__" : colors, "__themeVariables__" : variables }
	exec( compile( source, styleSheetModule.__file__, "exec" ), namespace )

	# Update the original dicts in place so `styleColor()` and every module
	# that did `from ._StyleSheet import _styleColors` sees the theme too.
	styleSheetModule._styleColors.update( colors )
	styleSheetModule.substitutions.update( namespace["substitutions"] )
	styleSheetModule._styleSheet = namespace["_styleSheet"]
	sys.modules["GafferUI.Widget"]._styleSheet = namespace["_styleSheet"]

def __applyStandardStyle( theme ) :

	style = GafferUI.Style.getDefaultStyle()
	if not isinstance( style, GafferUI.StandardStyle ) :
		return
	for name, value in theme["gaffer"]["StandardStyle.Color"].items() :
		style.setColor( getattr( GafferUI.StandardStyle.Color, name ), imath.Color3f( *value["rgb"] ) )

	try :
		import IECoreGL
		loader = IECoreGL.FontLoader.defaultFontLoader()
		for textType, fileName in theme["gaffer"]["StandardStyle.fonts"].items() :
			font = loader.load( fileName ) # searched on IECORE_FONT_PATHS ($GAFFER_ROOT/fonts)
			if font is not None :
				style.setFont( getattr( GafferUI.Style.TextType, textType ), font )
	except Exception as e :
		IECore.msg( IECore.Msg.Level.Warning, "zzTheme", "GL font not loaded : {}".format( e ) )

def __resolve( path ) :

	o = None
	for i, part in enumerate( path.split( "." ) ) :
		if i == 0 :
			o = sys.modules.get( part ) or __import__( part )
		else :
			o = getattr( o, part )
	return o

def __applyMetadata( theme ) :

	md = theme["gaffer"]["Metadata"]
	for key in ( "nodeGadget:color", "nodule:color", "connectionGadget:color" ) :
		for target, rgb in md[key].items() :
			try :
				Gaffer.Metadata.registerValue( __resolve( target ), key, imath.Color3f( *rgb ) )
			except ( ImportError, AttributeError ) :
				pass # module not available in this build (e.g. no GafferDispatch)

if __path :
	with open( __path ) as f :
		__theme = json.load( f )
	__rebuildStyleSheet( __theme )
	__applyStandardStyle( __theme )
	__applyMetadata( __theme )
