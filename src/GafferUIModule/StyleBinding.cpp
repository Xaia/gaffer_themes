//////////////////////////////////////////////////////////////////////////
//
//  Copyright (c) 2012-2013, Image Engine Design Inc. All rights reserved.
//  Copyright (c) 2013-2014, John Haddon. All rights reserved.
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

#include "boost/python.hpp"

#include "StyleBinding.h"

#include "GafferUI/StandardStyle.h"
#include "GafferUI/Style.h"

#include "GafferBindings/SignalBinding.h"

#include "IECoreGL/Font.h"
#include "IECoreGL/Texture.h"

#include "IECorePython/RunTimeTypedBinding.h"

using namespace boost::python;
using namespace GafferBindings;
using namespace GafferUI;

namespace
{

struct UnarySlotCaller
{
	void operator()( boost::python::object slot, StylePtr s )
	{
		slot( s );
	}
};

IECoreGL::FontPtr getFont( StandardStyle &s, Style::TextType textType )
{
	return const_cast<IECoreGL::Font *>( s.getFont( textType ) );
}

} // namespace

void GafferUIModule::bindStyle()
{
	{
		scope s = IECorePython::RunTimeTypedClass<Style>()

			.def( "renderImage", &Style::renderImage )
			.def( "renderLine", &Style::renderLine )
			.def( "renderSolidRectangle", &Style::renderSolidRectangle )
			.def( "renderRectangle", &Style::renderRectangle )

			.def( "characterBound", &Style::characterBound )
			.def( "textBound", &Style::textBound )
			.def( "renderText", &Style::renderText )
			.def( "renderWrappedText", &Style::renderWrappedText )

			.def( "renderFrame", &Style::renderFrame )
			.def( "renderSelectionBox", &Style::renderSelectionBox )
			.def( "renderHorizontalRule", &Style::renderHorizontalRule )

			.def( "renderNodeFrame", &Style::renderNodeFrame )
			.def(
				"renderNodule",
				static_cast<void (Style::*)( float, Style::State, const Imath::Color3f * ) const>( &Style::renderNodule )
			)
			.def(
				"renderConnection",
				static_cast<void (Style::*)( const Imath::V3f &, const Imath::V3f &, const Imath::V3f &, const Imath::V3f &, Style::State, const Imath::Color3f * ) const>( &Style::renderConnection )
			)
			.def( "renderBackdrop", &Style::renderBackdrop )

			.def( "renderTranslateHandle", &Style::renderTranslateHandle )
			.def( "renderRotateHandle", &Style::renderRotateHandle )
			.def( "renderScaleHandle", &Style::renderScaleHandle )

			.def( "changedSignal", &Style::changedSignal, return_internal_reference<1>() )
			.def( "getDefaultStyle", &Style::getDefaultStyle ).staticmethod( "getDefaultStyle" )
			.def( "setDefaultStyle", &Style::setDefaultStyle ).staticmethod( "setDefaultStyle" )

		;

		enum_<Style::State>( "State" )
			.value( "NormalState", Style::NormalState )
			.value( "DisabledState", Style::DisabledState )
			.value( "HighlightedState", Style::HighlightedState )
		;

		enum_<Style::TextType>( "TextType" )
			.value( "LabelText", Style::LabelText )
			.value( "BodyText", Style::BodyText )
			.value( "HeadingText", Style::HeadingText )
			.value( "LastText", Style::LastText )
		;

		enum_<Style::Axes>( "Axes" )
			.value( "X", Style::X )
			.value( "Y", Style::Y )
			.value( "Z", Style::Z )
			.value( "XY", Style::XY )
			.value( "XZ", Style::XZ )
			.value( "YZ", Style::YZ )
			.value( "XYZ", Style::XYZ )
		;

		enum_<Style::NoduleShape>( "NoduleShape" )
			.value( "Circle", Style::NoduleShape::Circle )
			.value( "Capsule", Style::NoduleShape::Capsule )
			.value( "Diamond", Style::NoduleShape::Diamond )
			.value( "Ring", Style::NoduleShape::Ring )
			.value( "HollowCapsule", Style::NoduleShape::HollowCapsule )
		;

		SignalClass<Style::UnarySignal, DefaultSignalCaller<Style::UnarySignal>, UnarySlotCaller>( "UnarySignal" );

	}

	{
		scope s = IECorePython::RunTimeTypedClass<StandardStyle>()
			.def( init<>() )
			.def( "setColor", &StandardStyle::setColor )
			.def( "getColor", &StandardStyle::getColor, return_value_policy<copy_const_reference>() )
			.def( "setFont", &StandardStyle::setFont )
			.def( "getFont", &getFont )
			.def( "setFontScale", &StandardStyle::setFontScale )
			.def( "getFontScale", &StandardStyle::getFontScale )
			.def( "setNodeHighlightMode", &StandardStyle::setNodeHighlightMode )
			.def( "getNodeHighlightMode", &StandardStyle::getNodeHighlightMode )
			.def( "setNodeRingWidth", &StandardStyle::setNodeRingWidth )
			.def( "getNodeRingWidth", &StandardStyle::getNodeRingWidth )
			.def( "setNodeRingOffset", &StandardStyle::setNodeRingOffset )
			.def( "getNodeRingOffset", &StandardStyle::getNodeRingOffset )
			.def( "setNodeFocusMode", &StandardStyle::setNodeFocusMode )
			.def( "getNodeFocusMode", &StandardStyle::getNodeFocusMode )
			.def( "setBackdropCornerRadius", &StandardStyle::setBackdropCornerRadius )
			.def( "getBackdropCornerRadius", &StandardStyle::getBackdropCornerRadius )
			.def( "setGraphGridVisible", &StandardStyle::setGraphGridVisible )
			.def( "getGraphGridVisible", &StandardStyle::getGraphGridVisible )
			.def( "setConnectionWidth", &StandardStyle::setConnectionWidth, ( arg( "maxWidth" ), arg( "minWidth" ) = 0.5f ) )
			.def( "getConnectionMaxWidth", &StandardStyle::getConnectionMaxWidth )
			.def( "getConnectionMinWidth", &StandardStyle::getConnectionMinWidth )
			.def( "setAuxiliaryConnectionWidth", &StandardStyle::setAuxiliaryConnectionWidth )
			.def( "getAuxiliaryConnectionWidth", &StandardStyle::getAuxiliaryConnectionWidth )
			.def( "setConnectionDashPattern", &StandardStyle::setConnectionDashPattern )
			.def( "getConnectionDashLength", &StandardStyle::getConnectionDashLength )
			.def( "getConnectionGapLength", &StandardStyle::getConnectionGapLength )
		;

		enum_<StandardStyle::NodeHighlightMode>( "NodeHighlightMode" )
			.value( "Fill", StandardStyle::NodeHighlightMode::Fill )
			.value( "Ring", StandardStyle::NodeHighlightMode::Ring )
		;

		enum_<StandardStyle::NodeFocusMode>( "NodeFocusMode" )
			.value( "Region", StandardStyle::NodeFocusMode::Region )
			.value( "Badge", StandardStyle::NodeFocusMode::Badge )
		;

		enum_<StandardStyle::Color>( "Color" )
			.value( "BackgroundColor", StandardStyle::BackgroundColor )
			.value( "SunkenColor", StandardStyle::SunkenColor )
			.value( "RaisedColor", StandardStyle::RaisedColor )
			.value( "ForegroundColor", StandardStyle::ForegroundColor )
			.value( "HighlightColor", StandardStyle::HighlightColor )
			.value( "ConnectionColor", StandardStyle::ConnectionColor )
			.value( "AuxiliaryConnectionColor", StandardStyle::AuxiliaryConnectionColor )
			.value( "AnimationCurveColor", StandardStyle::AnimationCurveColor )
			.value( "FocusRegionColor", StandardStyle::FocusRegionColor )
			.value( "DisabledBlendColor", StandardStyle::DisabledBlendColor )
			.value( "BypassLineColor", StandardStyle::BypassLineColor )
			.value( "BypassLineActiveColor", StandardStyle::BypassLineActiveColor )
			.value( "BypassLineDynamicColor", StandardStyle::BypassLineDynamicColor )
			.value( "XAxisColor", StandardStyle::XAxisColor )
			.value( "YAxisColor", StandardStyle::YAxisColor )
			.value( "ZAxisColor", StandardStyle::ZAxisColor )
			.value( "NodeBorderColor", StandardStyle::NodeBorderColor )
			.value( "LastColor", StandardStyle::LastColor )
		;
	}
}
