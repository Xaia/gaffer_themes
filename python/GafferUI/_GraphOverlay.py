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

import weakref

import imath

import IECore

import Gaffer
import GafferUI

from PySide6 import QtCore
from PySide6 import QtGui
from PySide6 import QtWidgets

def _isLightStyle() :

	style = GafferUI.Style.getDefaultStyle()
	if isinstance( style, GafferUI.StandardStyle ) :
		bg = style.getColor( GafferUI.StandardStyle.Color.BackgroundColor )
		lum = 0.2126 * bg[0] + 0.7152 * bg[1] + 0.0722 * bg[2]
		return lum > 0.5
	return False

class _MinimapWidget( QtWidgets.QWidget ) :

	def __init__( self, graphEditor, parent ) :

		QtWidgets.QWidget.__init__( self, parent )
		self.__graphEditorRef = weakref.ref( graphEditor )
		self.__dragging = False
		self.__worldBounds = None
		self.__scale = 1.0
		self.__offset = QtCore.QPointF( 0.0, 0.0 )

		self.setFixedSize( 212, 112 )
		self.setAttribute( QtCore.Qt.WidgetAttribute.WA_TranslucentBackground, True )
		self.setCursor( QtCore.Qt.CursorShape.OpenHandCursor )
		self.setToolTip( "Graph Minimap (click or drag to pan)" )

	def _reposition( self ) :

		parent = self.parentWidget()
		if parent is None :
			return
		margin = 12
		x = max( margin, parent.width() - self.width() - margin )
		y = max( margin, parent.height() - self.height() - margin )
		self.move( x, y )
		self.raise_()

	def __graphInfo( self ) :

		ge = self.__graphEditorRef()
		if ge is None :
			return None, None, None
		try :
			gg = ge.graphGadget()
			vp = ge.graphGadgetWidget().getViewportGadget()
		except Exception :
			return None, None, None
		return ge, gg, vp

	def __computeMapping( self, gg, vp ) :

		root = gg.getRoot()
		if root is None :
			return None

		worldBox = imath.Box2f()
		nodeRects = []
		selection = None
		script = root if isinstance( root, Gaffer.ScriptNode ) else root.scriptNode()
		if script is not None :
			selection = script.selection()

		for node in root.children( Gaffer.Node ) :
			ng = gg.nodeGadget( node )
			if ng is None :
				continue
			tb = ng.transformedBound( gg )
			if tb.isEmpty() :
				continue
			b2 = imath.Box2f( imath.V2f( tb.min().x, tb.min().y ), imath.V2f( tb.max().x, tb.max().y ) )
			worldBox.extendBy( b2 )
			isBackdrop = isinstance( node, Gaffer.Backdrop )
			isSelected = selection is not None and node in selection
			isError = False
			errChild = ng.getChild( "__error" )
			if errChild is not None :
				try :
					isError = bool( errChild.getToolTip( IECore.LineSegment3f() ) )
				except Exception :
					isError = False
			nodeRects.append( ( b2, isBackdrop, isSelected, isError ) )

		vpSize = vp.getViewport()
		if vpSize.x <= 0 or vpSize.y <= 0 :
			return None

		vpMin = vp.rasterToGadgetSpace( imath.V2f( 0.0, float( vpSize.y ) ), gg ).p0
		vpMax = vp.rasterToGadgetSpace( imath.V2f( float( vpSize.x ), 0.0 ), gg ).p0
		viewBox = imath.Box2f(
			imath.V2f( min( vpMin.x, vpMax.x ), min( vpMin.y, vpMax.y ) ),
			imath.V2f( max( vpMin.x, vpMax.x ), max( vpMin.y, vpMax.y ) ),
		)
		if worldBox.isEmpty() :
			worldBox = imath.Box2f( viewBox )
		else :
			worldBox.extendBy( viewBox )

		pad = max( worldBox.size().x, worldBox.size().y ) * 0.08 + 6.0
		worldBox.setMin( worldBox.min() - imath.V2f( pad, pad ) )
		worldBox.setMax( worldBox.max() + imath.V2f( pad, pad ) )

		wSize = worldBox.size()
		if wSize.x <= 1e-4 or wSize.y <= 1e-4 :
			return None

		innerPad = 8.0
		availW = self.width() - 2.0 * innerPad
		availH = self.height() - 2.0 * innerPad
		scale = min( availW / wSize.x, availH / wSize.y )
		usedW = wSize.x * scale
		usedH = wSize.y * scale
		offX = innerPad + ( availW - usedW ) * 0.5
		offY = innerPad + ( availH - usedH ) * 0.5

		self.__worldBounds = worldBox
		self.__scale = scale
		self.__offset = QtCore.QPointF( offX, offY )
		return worldBox, viewBox, nodeRects, scale, offX, offY

	def __worldToMini( self, worldBox, scale, offX, offY, pt ) :

		x = offX + ( pt.x - worldBox.min().x ) * scale
		y = offY + ( worldBox.max().y - pt.y ) * scale
		return QtCore.QPointF( x, y )

	def __panToMiniPos( self, pos ) :

		ge, gg, vp = self.__graphInfo()
		if gg is None or self.__worldBounds is None or self.__scale <= 1e-6 :
			return
		wx = self.__worldBounds.min().x + ( pos.x() - self.__offset.x() ) / self.__scale
		wy = self.__worldBounds.max().y - ( pos.y() - self.__offset.y() ) / self.__scale

		vpSize = vp.getViewport()
		curMin = vp.rasterToGadgetSpace( imath.V2f( 0.0, float( vpSize.y ) ), gg ).p0
		curMax = vp.rasterToGadgetSpace( imath.V2f( float( vpSize.x ), 0.0 ), gg ).p0
		halfW = abs( curMax.x - curMin.x ) * 0.5
		halfH = abs( curMax.y - curMin.y ) * 0.5
		targetBox = imath.Box3f(
			imath.V3f( wx - halfW, wy - halfH, 0.0 ),
			imath.V3f( wx + halfW, wy + halfH, 0.0 ),
		)
		vp.frame( targetBox )
		self.update()

	def mousePressEvent( self, event ) :

		if event.button() == QtCore.Qt.MouseButton.LeftButton :
			self.__dragging = True
			self.setCursor( QtCore.Qt.CursorShape.ClosedHandCursor )
			self.__panToMiniPos( event.position() )
			event.accept()
			return
		QtWidgets.QWidget.mousePressEvent( self, event )

	def mouseMoveEvent( self, event ) :

		if self.__dragging :
			self.__panToMiniPos( event.position() )
			event.accept()
			return
		QtWidgets.QWidget.mouseMoveEvent( self, event )

	def mouseReleaseEvent( self, event ) :

		if self.__dragging and event.button() == QtCore.Qt.MouseButton.LeftButton :
			self.__dragging = False
			self.setCursor( QtCore.Qt.CursorShape.OpenHandCursor )
			event.accept()
			return
		QtWidgets.QWidget.mouseReleaseEvent( self, event )

	def paintEvent( self, event ) :

		ge, gg, vp = self.__graphInfo()
		if gg is None :
			return

		isLight = _isLightStyle()

		painter = QtGui.QPainter( self )
		painter.setRenderHint( QtGui.QPainter.RenderHint.Antialiasing, True )

		rect = QtCore.QRectF( 0.5, 0.5, self.width() - 1.0, self.height() - 1.0 )
		if isLight :
			painter.setPen( QtGui.QPen( QtGui.QColor( 184, 191, 204, 225 ), 1.0 ) )
			painter.setBrush( QtGui.QBrush( QtGui.QColor( 243, 245, 248, 236 ) ) )
		else :
			painter.setPen( QtGui.QPen( QtGui.QColor( 74, 77, 83, 210 ), 1.0 ) )
			painter.setBrush( QtGui.QBrush( QtGui.QColor( 28, 29, 32, 232 ) ) )
		painter.drawRoundedRect( rect, 8.0, 8.0 )

		mapping = self.__computeMapping( gg, vp )
		if mapping is None :
			return
		worldBox, viewBox, nodeRects, scale, offX, offY = mapping

		# Backdrops first
		for b2, isBackdrop, isSelected, isError in nodeRects :
			if not isBackdrop :
				continue
			p0 = self.__worldToMini( worldBox, scale, offX, offY, imath.V2f( b2.min().x, b2.max().y ) )
			p1 = self.__worldToMini( worldBox, scale, offX, offY, imath.V2f( b2.max().x, b2.min().y ) )
			r = QtCore.QRectF( p0, p1 ).normalized()
			if isLight :
				painter.setPen( QtGui.QPen( QtGui.QColor( 186, 193, 205, 190 ), 1.0 ) )
				painter.setBrush( QtGui.QBrush( QtGui.QColor( 218, 223, 232, 165 ) ) )
			else :
				painter.setPen( QtGui.QPen( QtGui.QColor( 59, 61, 66, 180 ), 1.0 ) )
				painter.setBrush( QtGui.QBrush( QtGui.QColor( 40, 42, 46, 165 ) ) )
			painter.drawRoundedRect( r, 2.0, 2.0 )

		# Nodes on top
		for b2, isBackdrop, isSelected, isError in nodeRects :
			if isBackdrop :
				continue
			p0 = self.__worldToMini( worldBox, scale, offX, offY, imath.V2f( b2.min().x, b2.max().y ) )
			p1 = self.__worldToMini( worldBox, scale, offX, offY, imath.V2f( b2.max().x, b2.min().y ) )
			r = QtCore.QRectF( p0, p1 ).normalized()
			if r.width() < 4.0 :
				r.setWidth( 4.0 )
			if r.height() < 2.5 :
				r.setHeight( 2.5 )
			if isError :
				color = QtGui.QColor( 212, 63, 58 ) if isLight else QtGui.QColor( 242, 96, 90 )
			elif isSelected :
				color = QtGui.QColor( 37, 111, 214 ) if isLight else QtGui.QColor( 90, 162, 240 )
			else :
				color = QtGui.QColor( 118, 127, 142 ) if isLight else QtGui.QColor( 104, 108, 117 )
			painter.setPen( QtCore.Qt.PenStyle.NoPen )
			painter.setBrush( QtGui.QBrush( color ) )
			painter.drawRoundedRect( r, 1.5, 1.5 )

		# Live viewport rectangle
		vp0 = self.__worldToMini( worldBox, scale, offX, offY, imath.V2f( viewBox.min().x, viewBox.max().y ) )
		vp1 = self.__worldToMini( worldBox, scale, offX, offY, imath.V2f( viewBox.max().x, viewBox.min().y ) )
		vr = QtCore.QRectF( vp0, vp1 ).normalized()
		if isLight :
			painter.setPen( QtGui.QPen( QtGui.QColor( 37, 111, 214, 210 ), 1.0 ) )
			painter.setBrush( QtGui.QBrush( QtGui.QColor( 37, 111, 214, 26 ) ) )
		else :
			painter.setPen( QtGui.QPen( QtGui.QColor( 90, 162, 240, 200 ), 1.0 ) )
			painter.setBrush( QtGui.QBrush( QtGui.QColor( 90, 162, 240, 24 ) ) )
		painter.drawRoundedRect( vr, 2.0, 2.0 )

class _ZoomBadge( QtWidgets.QLabel ) :

	def __init__( self, graphEditor, parent ) :

		QtWidgets.QLabel.__init__( self, "100%", parent )
		self.__graphEditorRef = weakref.ref( graphEditor )
		self.__isLight = None
		self.refreshStyle()
		self.setAttribute( QtCore.Qt.WidgetAttribute.WA_TransparentForMouseEvents, True )
		self.adjustSize()

	def refreshStyle( self ) :

		isLight = _isLightStyle()
		if isLight == self.__isLight :
			return
		self.__isLight = isLight
		if isLight :
			self.setStyleSheet(
				"QLabel {"
				" background-color: rgba(243, 245, 248, 232);"
				" color: #4e5664;"
				" border: 1px solid #c4cbd6;"
				" border-radius: 5px;"
				" padding: 2px 7px;"
				" font-family: 'JetBrains Mono', 'Consolas', monospace;"
				" font-size: 11px;"
				"}"
			)
		else :
			self.setStyleSheet(
				"QLabel {"
				" background-color: rgba(34, 35, 38, 225);"
				" color: #a2a6ad;"
				" border: 1px solid #3b3d42;"
				" border-radius: 5px;"
				" padding: 2px 7px;"
				" font-family: 'JetBrains Mono', 'Consolas', monospace;"
				" font-size: 11px;"
				"}"
			)
		self.update()

	def updateZoom( self ) :

		ge = self.__graphEditorRef()
		if ge is None :
			return
		try :
			vp = ge.graphGadgetWidget().getViewportGadget()
			gg = ge.graphGadget()
			p0 = vp.rasterToGadgetSpace( imath.V2f( 0.0, 0.0 ), gg ).p0
			p1 = vp.rasterToGadgetSpace( imath.V2f( 100.0, 0.0 ), gg ).p0
			gadgetPer100Px = abs( p1.x - p0.x )
			if gadgetPer100Px > 1e-4 :
				pct = int( round( ( 10.0 / gadgetPer100Px ) * 100.0 ) )
				pct = max( 5, min( 400, pct ) )
				self.setText( "{}%".format( pct ) )
				self.adjustSize()
		except Exception :
			pass

	def _reposition( self ) :

		parent = self.parentWidget()
		if parent is None :
			return
		self.move( 10, 10 )
		self.raise_()

class _ResizeFilter( QtCore.QObject ) :

	def __init__( self, minimap, zoomBadge, parent ) :

		QtCore.QObject.__init__( self, parent )
		self.__minimap = minimap
		self.__zoomBadge = zoomBadge

	def eventFilter( self, obj, event ) :

		if event.type() in ( QtCore.QEvent.Type.Resize, QtCore.QEvent.Type.Show ) :
			self.__minimap._reposition()
			self.__zoomBadge._reposition()
		return False

class _GraphOverlayManager( QtCore.QObject ) :

	def __init__( self, applicationRoot ) :

		QtCore.QObject.__init__( self )
		self.__applicationRoot = applicationRoot
		self.__attachedEditors = set()
		self.__minimaps = []
		self.__zoomBadges = []
		self.__editedNodes = set()

		self.__timer = QtCore.QTimer( self )
		self.__timer.setInterval( 450 )
		self.__timer.timeout.connect( self.__refresh )
		self.__timer.start()

	def __attachToGraphEditor( self, graphEditor ) :

		editorId = id( graphEditor )
		if editorId in self.__attachedEditors :
			return
		self.__attachedEditors.add( editorId )

		qtParent = graphEditor.graphGadgetWidget()._qtWidget()
		minimap = _MinimapWidget( graphEditor, qtParent )
		zoomBadge = _ZoomBadge( graphEditor, qtParent )
		flt = _ResizeFilter( minimap, zoomBadge, qtParent )
		qtParent.installEventFilter( flt )
		minimap._reposition()
		zoomBadge._reposition()
		minimap.show()
		zoomBadge.show()

		vp = graphEditor.graphGadgetWidget().getViewportGadget()
		def _onPreRender( _vp, mRef = weakref.ref( minimap ), zRef = weakref.ref( zoomBadge ) ) :
			m = mRef()
			if m is not None :
				m.update()
			z = zRef()
			if z is not None :
				z.updateZoom()
		vp.preRenderSignal().connect( _onPreRender, scoped = False )

		self.__minimaps.append( weakref.ref( minimap ) )
		self.__zoomBadges.append( weakref.ref( zoomBadge ) )

	def __computeBadges( self, node ) :

		badges = []
		hasExpr = False
		hasSheet = False
		hasAnim = False

		for plug in Gaffer.Plug.RecursiveInputRange( node ) :
			if not hasAnim :
				try :
					if Gaffer.Animation.isAnimated( plug ) :
						hasAnim = True
				except Exception :
					pass
			src = plug.source()
			if src is not None and src.node() is not node :
				srcNode = src.node()
				if isinstance( srcNode, Gaffer.Expression ) :
					hasExpr = True
				elif isinstance( srcNode, Gaffer.Spreadsheet ) :
					hasSheet = True

		if hasExpr :
			badges.append( "expr" )
		if hasSheet :
			badges.append( "sheet" )
		if hasAnim :
			badges.append( "anim" )
		if isinstance( node, ( Gaffer.ContextVariables, Gaffer.ContextQuery ) ) :
			badges.append( "ctx" )
		if isinstance( node, Gaffer.Reference ) :
			badges.append( "ref" )
		if Gaffer.MetadataAlgo.readOnly( node ) :
			badges.append( "lock" )

		return badges

	def __refresh( self ) :

		if self.__applicationRoot is None or "scripts" not in self.__applicationRoot :
			return

		currentEdited = set()

		for script in self.__applicationRoot["scripts"].children( Gaffer.ScriptNode ) :
			sw = GafferUI.ScriptWindow.acquire( script, createIfNecessary = False )
			if sw is not None :
				layout = sw.getLayout()
				if layout is not None :
					for ge in layout.editors( GafferUI.GraphEditor ) :
						self.__attachToGraphEditor( ge )
					for ne in layout.editors( GafferUI.NodeEditor ) :
						try :
							nodeSet = ne.getNodeSet()
							if nodeSet is None or not isinstance( nodeSet, Gaffer.StandardSet ) :
								continue
							if (
								not nodeSet.isSame( script.selection() )
								and not nodeSet.isSame( script.focusSet() )
								and len( nodeSet ) > 0
							) :
								node = nodeSet[-1]
								if isinstance( node, Gaffer.Node ) :
									currentEdited.add( node )
						except Exception :
							pass

			for node in script.children( Gaffer.Node ) :
				if isinstance( node, ( Gaffer.Backdrop, Gaffer.Dot ) ) :
					continue
				desired = self.__computeBadges( node )
				existing = Gaffer.Metadata.value( node, "nodeGadget:badges" )
				existingList = list( existing ) if existing is not None else []
				if desired and desired != existingList and not existingList :
					Gaffer.Metadata.registerValue( node, "nodeGadget:badges", IECore.StringVectorData( desired ), persistent = False )

		for oldNode in list( self.__editedNodes - currentEdited ) :
			try :
				if oldNode.parent() is not None :
					Gaffer.Metadata.deregisterValue( oldNode, "nodeGadget:editing" )
			except Exception :
				pass
		for newNode in list( currentEdited - self.__editedNodes ) :
			try :
				Gaffer.Metadata.registerValue( newNode, "nodeGadget:editing", True, persistent = False )
			except Exception :
				pass
		self.__editedNodes = currentEdited

		aliveMinimaps = []
		for ref in self.__minimaps :
			m = ref()
			if m is not None :
				m._reposition()
				m.update()
				aliveMinimaps.append( ref )
		self.__minimaps = aliveMinimaps

	def refreshOverlays( self, visible = True ) :

		for ref in self.__minimaps :
			m = ref()
			if m is not None :
				m.setVisible( visible )
				if visible :
					m._reposition()
					m.update()
		for ref in self.__zoomBadges :
			z = ref()
			if z is not None :
				z.setVisible( visible )
				if visible :
					z.refreshStyle()
					z._reposition()

__manager = None

def install( applicationRoot ) :

	global __manager
	if QtWidgets.QApplication.instance() is None :
		return
	if applicationRoot is None :
		return
	if __manager is not None :
		__manager.refreshOverlays( visible = True )
		return
	__manager = _GraphOverlayManager( applicationRoot )

def uninstall() :

	if __manager is not None :
		__manager.refreshOverlays( visible = False )
