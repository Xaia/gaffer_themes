//////////////////////////////////////////////////////////////////////////
//
//  Copyright (c) 2011-2014, John Haddon. All rights reserved.
//  Copyright (c) 2012-2013, Image Engine Design Inc. All rights reserved.
//
//  Redistribution and use in source and binary forms, with or without
//  modification, are permitted provided that the following conditions are
//  met:
//
//      * Redistributions of source code must retain the above
//        copyright notice, this list of conditions and the following
//        disclaimer.
//
//      * Redistributions in binary form must reproduce the above
//        copyright notice, this list of conditions and the following
//        disclaimer in the documentation and/or other materials provided with
//        the distribution.
//
//      * Neither the name of John Haddon nor the names of
//        any other contributors to this software may be used to endorse or
//        promote products derived from this software without specific prior
//        written permission.
//
//  THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS
//  IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
//  THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
//  PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
//  CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
//  EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
//  PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
//  PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
//  LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
//  NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
//  SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
//
//////////////////////////////////////////////////////////////////////////

#pragma once

#include "GafferUI/Style.h"

#include "IECore/Export.h"

IECORE_PUSH_DEFAULT_VISIBILITY
#include "Imath/ImathColor.h"
IECORE_POP_DEFAULT_VISIBILITY

#include <array>

namespace IECoreGL
{

IE_CORE_FORWARDDECLARE( Font )
IE_CORE_FORWARDDECLARE( Shader )
IE_CORE_FORWARDDECLARE( State )

} // namespace IECoreGL

namespace GafferUI
{

class GAFFERUI_API StandardStyle : public Style
{

	public :

		StandardStyle();
		~StandardStyle() override;

		IE_CORE_DECLARERUNTIMETYPEDEXTENSION( GafferUI::StandardStyle, StandardStyleTypeId, Style );

		void bind( const Style *currentStyle=nullptr ) const override;

		void renderImage( const Imath::Box2f &box, const IECoreGL::Texture *texture ) const override;
		void renderLine( const IECore::LineSegment3f &line, float width=0.5, const Imath::Color4f *userColor = nullptr ) const override;
		void renderSolidRectangle( const Imath::Box2f &box ) const override;
		void renderRectangle( const Imath::Box2f &box ) const override;

		Imath::Box3f characterBound( TextType textType ) const override;
		Imath::Box3f textBound( TextType type, const std::string &text ) const override;
		void renderText( TextType type, const std::string &text, State state = NormalState, const Imath::Color4f *userColor = nullptr ) const override;
		void renderWrappedText( TextType textType, const std::string &text, const Imath::Box2f &bound, State state = NormalState ) const override;

		void renderFrame( const Imath::Box2f &frame, float borderWidth, State state = NormalState ) const override;
		void renderSelectionBox( const Imath::Box2f &box ) const override;
		void renderHorizontalRule( const Imath::V2f &center, float length, State state = NormalState ) const override;

		void renderNodeFrame( const Imath::Box2f &contents, float borderWidth, State state = NormalState, const Imath::Color3f *userColor = nullptr ) const override;
		void renderNodeFocusRegion( const Imath::Box2f &contents, float borderWidth, State state = NormalState ) const override;
		void renderNodule( float radius, State state = NormalState, const Imath::Color3f *userColor = nullptr ) const override;
		void renderNodule( float radius, NoduleShape shape, const Imath::V2f &axis, State state = NormalState, const Imath::Color3f *userColor = nullptr ) const override;
		void renderConnection( const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent, State state = NormalState, const Imath::Color3f *userColor = nullptr ) const override;
		void renderConnection( const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent, State state, const Imath::Color3f *userColor, const ConnectionOptions &options ) const override;
		Imath::V3f closestPointOnConnection( const Imath::V3f &p, const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent ) const override;
		void renderAuxiliaryConnection( const Imath::Box2f &srcNodeFrame, const Imath::Box2f &dstNodeFrame, State state ) const override;
		void renderAuxiliaryConnection( const Imath::V2f &srcPosition, const Imath::V2f &srcTangent, const Imath::V2f &dstPosition, const Imath::V2f &dstTangent, State state ) const override;
		void renderBackdrop( const Imath::Box2f &box, State state = NormalState, const Imath::Color3f *userColor = nullptr ) const override;
		Imath::V2f renderAnnotation( const Imath::V2f &origin, const std::string &text, State state = NormalState, const Imath::Color3f *userColor = nullptr ) const override;

		void renderTranslateHandle( Axes axes, State state = NormalState ) const override;
		void renderRotateHandle( Axes axes, State state = NormalState, const Imath::V3f &highlightVector = Imath::V3f( 0 ) ) const override;
		void renderScaleHandle( Axes axes, State state = NormalState ) const override;

		void renderAnimationCurve( const std::vector< Imath::V2f > &vertices, bool inKeyRange, State state, const Imath::Color3f *userColor = nullptr ) const override;
		void renderAnimationKey( const Imath::V2f &position, State state, float size = 2.0, const Imath::Color3f *userColor = nullptr ) const override;

		enum Color
		{
			BackgroundColor,
			SunkenColor,
			RaisedColor,
			ForegroundColor,
			HighlightColor,
			ConnectionColor,
			AuxiliaryConnectionColor,
			AnimationCurveColor,
			FocusRegionColor,
			DisabledBlendColor,
			BypassLineColor,
			BypassLineActiveColor,
			BypassLineDynamicColor,
			XAxisColor,
			YAxisColor,
			ZAxisColor,
			NodeBorderColor,
			LastColor
		};

		void setColor( Color c, Imath::Color3f v );
		const Imath::Color3f &getColor( Color c ) const;

		void setFont( TextType textType, IECoreGL::FontPtr font );
		const IECoreGL::Font *getFont( TextType textType ) const;

		/// \todo Perhaps this should be something on the IECore or
		/// IECoreGL Font classes?
		void setFontScale( TextType textType, float scale );
		float getFontScale( TextType textType ) const;

		enum class NodeHighlightMode
		{
			Fill,
			Ring
		};

		void setNodeHighlightMode( NodeHighlightMode mode );
		NodeHighlightMode getNodeHighlightMode() const;

		/// Width of the highlight ring in raster pixels when `NodeHighlightMode::Ring` is active.
		void setNodeRingWidth( float width );
		float getNodeRingWidth() const;

		/// Gap between the node frame and the highlight ring in raster pixels.
		void setNodeRingOffset( float offset );
		float getNodeRingOffset() const;

		enum class NodeFocusMode
		{
			Region,
			Badge
		};

		void setNodeFocusMode( NodeFocusMode mode );
		NodeFocusMode getNodeFocusMode() const;

		/// Corner radius in graph units for backdrops. Defaults to `0.0` (sharp rectangle).
		void setBackdropCornerRadius( float radius );
		float getBackdropCornerRadius() const;

		/// Controls whether a subtle dot grid is rendered behind the graph canvas.
		/// Defaults to `false`.
		void setGraphGridVisible( bool visible );
		bool getGraphGridVisible() const;

		/// Returns the current size of one raster pixel in gadget units (updated on `bind()`).
		float pixelSize() const;

		/// Controls the maximum and minimum connection line width in graph units.
		/// Defaults to `( 1.5, 0.5 )`.
		void setConnectionWidth( float maxWidth, float minWidth = 0.5f );
		float getConnectionMaxWidth() const;
		float getConnectionMinWidth() const;

		/// Controls the auxiliary connection line width in graph units.
		/// Defaults to `0.2`.
		void setAuxiliaryConnectionWidth( float width );
		float getAuxiliaryConnectionWidth() const;

		/// Controls dash and gap lengths (in graph units) for dashed connections.
		/// Defaults to `( 1.4, 1.0 )`.
		void setConnectionDashPattern( float dashLength, float gapLength );
		float getConnectionDashLength() const;
		float getConnectionGapLength() const;

	private :

		void renderConnectionInternal( const Imath::V3f &srcPosition, const Imath::V3f &srcTangent, const Imath::V3f &dstPosition, const Imath::V3f &dstTangent ) const;
		static unsigned int connectionDisplayList();

		void renderFrameInternal( const Imath::Box2f &contents, float padding, float borderWidth, const Imath::Color3f &userColor, float ringWidth = 0.0f ) const;

		static IECoreGL::Shader *shader();
		static int g_borderParameter;
		static int g_borderRadiusParameter;
		static int g_borderWidthParameter;
		static int g_borderColorParameter;
		static int g_ringWidthParameter;
		static int g_edgeAntiAliasingParameter;
		static int g_textureParameter;
		static int g_textureTypeParameter;
		static int g_isCurveParameter;
		static int g_endPointSizeParameter;
		static int g_v0Parameter;
		static int g_v1Parameter;
		static int g_t0Parameter;
		static int g_t1Parameter;
		static int g_lineWidthParameter;
		static int g_dashLengthParameter;
		static int g_gapLengthParameter;
		static int g_curveLengthParameter;

		Imath::Color3f colorForState( Color c, State s, const Imath::Color3f *userColor = nullptr ) const;
		void updateAxesStates();
		std::array<Imath::Color3f, LastColor> m_colors;

		IECoreGL::FontPtr m_fonts[LastText];
		float m_fontScales[LastText];

		IECoreGL::StatePtr m_highlightState;
		std::array<IECoreGL::StatePtr, 7> m_axesStates;
		mutable float m_pixelSize;
		NodeHighlightMode m_nodeHighlightMode;
		float m_nodeRingWidth;
		float m_nodeRingOffset;
		NodeFocusMode m_nodeFocusMode;
		float m_backdropCornerRadius;
		bool m_graphGridVisible;
		float m_connectionMaxWidth;
		float m_connectionMinWidth;
		float m_auxiliaryConnectionWidth;
		float m_connectionDashLength;
		float m_connectionGapLength;

};

IE_CORE_DECLAREPTR( Style );

} // namespace GafferUI
