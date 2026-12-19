//////////////////////////////////////////////////////////////////////////
//
//  Copyright (c) 2011-2012, John Haddon. All rights reserved.
//  Copyright (c) 2011-2013, Image Engine Design Inc. All rights reserved.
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

#include "GafferUI/StandardNodeGadget.h"

#include "GafferUI/CompoundNodule.h"
#include "GafferUI/GraphGadget.h"
#include "GafferUI/ImageGadget.h"
#include "GafferUI/LinearContainer.h"
#include "GafferUI/NameGadget.h"
#include "GafferUI/Nodule.h"
#include "GafferUI/NoduleLayout.h"
#include "GafferUI/PlugAdder.h"
#include "GafferUI/SpacerGadget.h"
#include "GafferUI/StandardNodule.h"
#include "GafferUI/StandardStyle.h"
#include "GafferUI/Style.h"
#include "GafferUI/ViewportGadget.h"

#include "Gaffer/ComputeNode.h"
#include "Gaffer/DependencyNode.h"
#include "Gaffer/Metadata.h"
#include "Gaffer/MetadataAlgo.h"
#include "Gaffer/ParallelAlgo.h"
#include "Gaffer/PlugAlgo.h"
#include "Gaffer/ScriptNode.h"
#include "Gaffer/StandardSet.h"
#include "Gaffer/StringPlug.h"
#include "Gaffer/SubGraph.h"
#include "Gaffer/TypedObjectPlug.h"

#include "IECoreGL/GL.h"
#include "IECoreGL/Texture.h"

#include "IECore/MessageHandler.h"
#include "IECore/VectorTypedData.h"

#include <cmath>

#include "Imath/ImathBoxAlgo.h"

// Don't include Qt macros that stomp over common names like "signals"
#define QT_NO_KEYWORDS
#include "QtCore/QTimer"

#include "boost/algorithm/string/predicate.hpp"
#include "boost/bind/bind.hpp"

using namespace std;
using namespace boost::placeholders;
using namespace Imath;
using namespace Gaffer;
using namespace GafferUI;

namespace {

const float g_borderWidth = 0.5f;
const float g_maxFocusWidth = 2.0f;

const IECoreGL::Texture *focusIconTexture( bool focus, bool hover )
{
	static IECoreGL::ConstTexturePtr focusIconTextures[4] = {};

	if( !focusIconTextures[0] )
	{
		focusIconTextures[0] = ImageGadget::loadTexture( "focusOff.png" );
		focusIconTextures[1] = ImageGadget::loadTexture( "focusOn.png" );
		focusIconTextures[2] = ImageGadget::loadTexture( "focusOffHover.png" );
		focusIconTextures[3] = ImageGadget::loadTexture( "focusOnHover.png" );
	}
	return focusIconTextures[focus + 2 * hover].get();
}

//////////////////////////////////////////////////////////////////////////
// FocusGadget
//////////////////////////////////////////////////////////////////////////

class FocusGadget : public Gadget
{
	public :

		FocusGadget( StandardNodeGadget* parent )
			:	m_oval( false ),
				m_mouseOver( false )
		{
			buttonPressSignal().connect( boost::bind( &FocusGadget::buttonPressed, this, ::_1,  ::_2 ) );
			buttonReleaseSignal().connect( boost::bind( &FocusGadget::buttonRelease, this, ::_1,  ::_2 ) );
			enterSignal().connect( boost::bind( &FocusGadget::mouseEntered, this, ::_1,  ::_2 ) );
			leaveSignal().connect( boost::bind( &FocusGadget::mouseLeft, this, ::_1,  ::_2 ) );
			buttonDoubleClickSignal().connect( boost::bind( &FocusGadget::buttonDoubleClick, this, ::_1,  ::_2 ) );
			parent->enterSignal().connect( boost::bind( &FocusGadget::nodeMouseEntered, this, ::_1,  ::_2 ) );
			parent->leaveSignal().connect( boost::bind( &FocusGadget::nodeMouseLeft, this, ::_1,  ::_2 ) );

			// FocusGadget always stays attached to its parent StandardNodeGadget, this must never change,
			// since we later assume that parent() is a StandardNodeGadget
			parent->addChild( this );
		}

		~FocusGadget() override
		{
			// Make sure we don't leave around a dangling raw pointer after we destruct
			if( g_pendingHoveredFocus == this )
			{
				g_pendingHoveredFocus = nullptr;
			}
		}

		void setOval( bool oval )
		{
			m_oval = oval;
			dirty( DirtyType::Render );
		}

		bool getOval() const
		{
			return m_oval;
		}

		Imath::Box3f bound() const override
		{
			return Box3f();
		}

	protected :

		void toggleFocus()
		{
			StandardNodeGadget* parentNodeGadget = static_cast<StandardNodeGadget*>( parent() );
			if( ScriptNode *script = parentNodeGadget->node()->ancestor<ScriptNode>() )
			{
				if( script->getFocus() != parentNodeGadget->node() )
				{
					script->setFocus( parentNodeGadget->node() );
				}
				else
				{
					// Unfocus if we click the icon on the focussed node
					script->setFocus( nullptr );
				}
			}
		}

		bool buttonPressed( GadgetPtr gadget, const ButtonEvent &event )
		{
			return true;
		}

		bool buttonRelease( GadgetPtr gadget, const ButtonEvent &event )
		{
			if( m_mouseOver && event.button == ButtonEvent::Left )
			{
				toggleFocus();
			}

			return true;
		}

		bool mouseEntered( GadgetPtr gadget, const ButtonEvent &event )
		{
			m_mouseOver = true;
			dirty( DirtyType::Render );
			return false;
		}

		bool mouseLeft( GadgetPtr gadget, const ButtonEvent &event )
		{
			m_mouseOver = false;
			dirty( DirtyType::Render );
			return false;
		}

		bool buttonDoubleClick( GadgetPtr gadget, const ButtonEvent &event )
		{
			if( event.buttons==ButtonEvent::Left )
			{
				// A user might rapidly click on the focus to toggle on and off - it's more consistent if
				// all clicks are treated the same, even if they come fast enough to be classified as a "double click"
				toggleFocus();
			}

			return true;
		}

		bool nodeMouseEntered( GadgetPtr gadget, const ButtonEvent &event )
		{
			static QTimer focusGadgetTimer;
			static QMetaObject::Connection focusGadgetTimerCallback = focusGadgetTimer.callOnTimeout(
				[]{
					if( g_pendingHoveredFocus )
					{
						StandardNodeGadget* parentNodeGadget = static_cast<StandardNodeGadget*>( g_pendingHoveredFocus->parent() );
						if( !parentNodeGadget )
						{
							IECore::msg( IECore::Msg::Error, "FocusGadget::nodeMouseEntered", "Focus gadget hover timer triggered on unparented FocusGadget" );
							return;
						}
						g_hoveredFocus = g_pendingHoveredFocus;
						g_hoveredFocusNodePosition = parentNodeGadget->getTransform();
						g_pendingHoveredFocus->dirty( DirtyType::Render );
					}
				}
			);
			focusGadgetTimer.stop();
			focusGadgetTimer.setSingleShot( true );
			g_pendingHoveredFocus = this;
			focusGadgetTimer.start( 500 );
			return false;
		}

		bool nodeMouseLeft( GadgetPtr gadget, const ButtonEvent &event )
		{
			g_pendingHoveredFocus = nullptr;
			if( g_hoveredFocus )
			{
				g_hoveredFocus = nullptr;
				dirty( DirtyType::Render );
			}
			return false;
		}

		void renderLayer( Layer layer, const Style *style, RenderReason reason ) const override
		{
			Gadget::renderLayer( layer, style, reason );

			const StandardNodeGadget* parentNodeGadget = static_cast<const StandardNodeGadget*>( parent() );

			if( this == g_hoveredFocus && parentNodeGadget->getTransform() != g_hoveredFocusNodePosition )
			{
				// If we have moved, then we are being dragged, and we don't treat ourselves as hovered
				// when the node is being dragged
				g_hoveredFocus = nullptr;
			}

			bool focussed = parentNodeGadget->node()->ancestor<ScriptNode>()->getFocus() == parentNodeGadget->node();
			if( this == g_hoveredFocus || m_mouseOver || focussed || ( reason == RenderReason::Select) )
			{
				Box3f b = parentNodeGadget->bound();

				float borderWidth = parentNodeGadget->focusBorderWidth();

				float nodeBorder = g_borderWidth;
				float radius = sqrtf( 2.0f ) * ( borderWidth + nodeBorder ) - nodeBorder;

				V2f size = V2f( radius );

				V2f center;

				if( m_oval )
				{
					const V3f s = b.size();
					float nodeRadius = 0.5f * std::min( s.x, s.y );

					float offset = (1.0f/sqrtf(2.0f)) * ( nodeRadius + radius ) - nodeRadius;

					center = V2f( b.max.x + offset, b.max.y + offset);
				}
				else
				{
					center = V2f( b.max.x + borderWidth, b.max.y + borderWidth );

				}

				if( !isSelectionRender( reason ) )
				{
					const StandardStyle *standardStyle = IECore::runTimeCast<const StandardStyle>( style );
					const bool badgeFocusMode = standardStyle && standardStyle->getNodeFocusMode() == StandardStyle::NodeFocusMode::Badge;
					if( !badgeFocusMode || m_mouseOver || this == g_hoveredFocus )
					{
						style->renderImage( Box2f( center - size, center + size ), focusIconTexture( focussed, m_mouseOver) );
					}
				}
				else
				{
					if( reason == RenderReason::DragSelect )
					{
						// Not a target for dragging
						return;
					}

					// Render a circle for selection, instead of an icon which is treated as square by
					// the selection code
					style->renderFrame( Box2f( center, center ), size.x );
				}
			}
		}

		unsigned layerMask() const override
		{
			return (int)GraphLayer::Highlighting;
		}

		Imath::Box3f renderBound() const override
		{
			// There should be a simple heuristic that would give a max bound, but it's actually bit
			// tricky to find one, so the quickest approach is just to duplicate the logic from renderLayer
			float nodeBorder = g_borderWidth;
			float maxRadius = sqrtf( 2.0f ) * ( g_maxFocusWidth + nodeBorder ) - nodeBorder;
			V3f center;
			const StandardNodeGadget* parentNodeGadget = static_cast<const StandardNodeGadget*>( parent() );
			Box3f b = parentNodeGadget->bound();
			if( m_oval )
			{
				const V3f s = b.size();
				float nodeRadius = 0.5f * std::min( s.x, s.y );

				float offset = (1.0f/sqrtf(2.0f)) * ( nodeRadius + maxRadius ) - nodeRadius;

				center = V3f( b.max.x + offset, b.max.y + offset, 0.0f );
			}
			else
			{
				center = V3f( b.max.x + g_maxFocusWidth, b.max.y + g_maxFocusWidth, 0.0f );

			}

			return Box3f( center - V3f( maxRadius ), center + V3f( maxRadius ) );
		}

	private :

		bool m_oval;
		bool m_mouseOver;

		bool buttonPress( GadgetPtr gadget, const ButtonEvent &event );

		// A focus gadget that the cursor is currently over, but we aren't going to show it as hovered
		// until a time duration has elapsed.  Must be cleared if the FocusGadget it points to is destructed
		static FocusGadget *g_pendingHoveredFocus;

		// This pointer is never dereferenced, only compared to, so we don't need to worry about cleaning it up
		static FocusGadget *g_hoveredFocus;

		// The position of the node the hoveredFocus is attached to - if this node is moved, that means we are
		// dragging the node currently, and we will no longer treat it as hovered.
		static M44f g_hoveredFocusNodePosition;

};

FocusGadget *FocusGadget::g_pendingHoveredFocus = nullptr;
FocusGadget *FocusGadget::g_hoveredFocus = nullptr;
M44f FocusGadget::g_hoveredFocusNodePosition;

} // namespace

//////////////////////////////////////////////////////////////////////////
// ErrorGadget implementation
//////////////////////////////////////////////////////////////////////////

class ErrorIconGadget : public ImageGadget
{
	public :

		explicit ErrorIconGadget( const std::string &fileName )
			:	ImageGadget( fileName )
		{
		}

	protected :

		void renderLayer( Layer layer, const Style *style, RenderReason reason ) const override
		{
			if( !isSelectionRender( reason ) )
			{
				if( const StandardStyle *standardStyle = IECore::runTimeCast<const StandardStyle>( style ) )
				{
					if( standardStyle->getNodeHighlightMode() == StandardStyle::NodeHighlightMode::Ring )
					{
						return;
					}
				}
			}
			ImageGadget::renderLayer( layer, style, reason );
		}
};

class StandardNodeGadget::ErrorGadget : public Gadget
{

	public :

		ErrorGadget( const std::string &name = defaultName<ErrorGadget>() )
			:	Gadget( name ), m_image( new ErrorIconGadget( "gadgetError.png" ) )
		{
			m_image->setTransform( M44f().scale( V3f( .025 ) ) );
			addChild( m_image );
		}

		bool hasErrors() const
		{
			return !m_errors.empty();
		}

		std::string firstErrorSummary() const
		{
			if( m_errors.empty() )
			{
				return "";
			}
			std::string text = m_errors.begin()->second.error;
			// Strip markdown header "# Error on plug ...\n\n" added by StandardNodeGadget::error()
			const size_t sep = text.find( "\n\n" );
			if( sep != std::string::npos && sep + 2 < text.size() )
			{
				text = text.substr( sep + 2 );
			}
			const size_t nl = text.find( '\n' );
			if( nl != std::string::npos )
			{
				text = text.substr( 0, nl );
			}
			if( text.size() > 54 )
			{
				text = text.substr( 0, 51 ) + "...";
			}
			return text;
		}

		void addError( PlugPtr plug, const std::string &error )
		{
			PlugEntry &entry = m_errors[plug];
			entry.error = error;
			if( auto tracker = ContextTracker::acquireForFocus( plug.get() ) )
			{
				entry.trackedContext = tracker->context( plug.get() )->hash();
			}
			if( !entry.parentChangedConnection.connected() )
			{
				entry.parentChangedConnection = plug->parentChangedSignal().connect( boost::bind( &ErrorGadget::plugParentChanged, this, ::_1 ) );
			}
			m_image->setVisible( true );
			dirty( DirtyType::RenderBound );
		}

		void removeError( const Plug *plug )
		{
			const bool had = !m_errors.empty();
			m_errors.erase( plug );
			m_image->setVisible( m_errors.size() );
			if( had != !m_errors.empty() )
			{
				dirty( DirtyType::RenderBound );
			}
		}

		void removeStaleErrors( const ContextTracker *tracker )
		{
			// We call `removeError()` whenever a plug is dirtied, but that can
			// still leave errors lingering if the original error was a problem
			// of _context_ rather than plug values. So when the tracked context
			// changes, we remove any errors which occurred within a different
			// tracked context.
			const bool had = !m_errors.empty();
			for( auto it = m_errors.begin(); it != m_errors.end(); )
			{
				if( it->second.trackedContext != tracker->context( it->first.get() )->hash() )
				{
					it = m_errors.erase( it );
				}
				else
				{
					++it;
				}
			}
			m_image->setVisible( m_errors.size() );
			if( had != !m_errors.empty() )
			{
				dirty( DirtyType::RenderBound );
			}
		}

		std::string getToolTip( const IECore::LineSegment3f &position ) const override
		{
			std::string result = Gadget::getToolTip( position );
			if( !result.empty() )
			{
				return result;
			}

			std::set<std::string> reported;
			for( PlugErrors::const_iterator it = m_errors.begin(); it != m_errors.end(); ++it )
			{
				if( reported.find( it->second.error ) == reported.end() )
				{
					if( result.size() )
					{
						result += "\n";
					}
					result += it->second.error;
					reported.insert( it->second.error );
				}
			}
			return result;
		}

	private :

		void plugParentChanged( GraphComponent *plug )
		{
			if( !plug->parent() )
			{
				removeError( static_cast<Plug *>( plug ) );
			}
		}

		ImageGadgetPtr m_image;

		struct PlugEntry
		{
			std::string error;
			IECore::MurmurHash trackedContext;
			Signals::ScopedConnection parentChangedConnection;
		};

		using PlugErrors = std::map<ConstPlugPtr, PlugEntry>;
		PlugErrors m_errors;

};

//////////////////////////////////////////////////////////////////////////
// Internal utilities
//////////////////////////////////////////////////////////////////////////

namespace
{

bool canConnect( const DragDropEvent &event, const ConnectionCreator *destination )
{
	if( auto plug = IECore::runTimeCast<const Plug>( event.data.get() ) )
	{
		if( destination->canCreateConnection( plug ) )
		{
			return true;
		}
	}

	if( auto sourceCreator = IECore::runTimeCast<const ConnectionCreator>( event.sourceGadget.get() ) )
	{
		if( auto destinationNodule = IECore::runTimeCast<const Nodule>( destination ) )
		{
			return sourceCreator->canCreateConnection( destinationNodule->plug() );
		}
	}
	return false;
}

void connect( const DragDropEvent &event, ConnectionCreator *destination )
{
	if( auto plug = IECore::runTimeCast<Plug>( event.data.get() ) )
	{
		if( destination->canCreateConnection( plug ) )
		{
			UndoScope undoScope( plug->ancestor<ScriptNode>() );
			destination->createConnection( plug );
			return;
		}
	}

	if( auto sourceCreator = IECore::runTimeCast<ConnectionCreator>( event.sourceGadget.get() ) )
	{
		if( auto destinationNodule = IECore::runTimeCast<Nodule>( destination ) )
		{
			UndoScope undoScope( destinationNodule->plug()->ancestor<ScriptNode>() );
			sourceCreator->createConnection( destinationNodule->plug() );
		}
	}
}

bool hasStaticValue( const Gaffer::BoolPlug *plug )
{
	if( !PlugAlgo::dependsOnCompute( plug ) )
	{
		return true;
	}

	// Plug depends on a compute, but maybe we can determine
	// that the compute itself is disabled, and will output
	// a default value for the plug.

	auto source = plug->source<ValuePlug>();
	if( source == plug || source->direction() != Plug::Out )
	{
		return false;
	}

	auto sourceNode = IECore::runTimeCast<const DependencyNode>( source->node() );
	if( !sourceNode )
	{
		return false;
	}

	auto sourceEnabledPlug = sourceNode->enabledPlug();
	if( !sourceEnabledPlug || !hasStaticValue( sourceEnabledPlug ) || sourceEnabledPlug->getValue() )
	{
		return false;
	}

	// Node will just output a default value for the plug.
	return !sourceNode->correspondingInput( source );
}

} // namespace

//////////////////////////////////////////////////////////////////////////
// StandardNodeGadget implementation
//////////////////////////////////////////////////////////////////////////

GAFFER_GRAPHCOMPONENT_DEFINE_TYPE( StandardNodeGadget );

NodeGadget::NodeGadgetTypeDescription<StandardNodeGadget> StandardNodeGadget::g_nodeGadgetTypeDescription( Gaffer::Node::staticTypeId() );

static const float g_defaultMinWidth = 10.0f;
static IECore::InternedString g_minWidthKey( "nodeGadget:minWidth"  );
static IECore::InternedString g_paddingKey( "nodeGadget:padding"  );
static IECore::InternedString g_colorKey( "nodeGadget:color" );
static IECore::InternedString g_accentColorKey( "nodeGadget:accentColor" );
static IECore::InternedString g_shapeKey( "nodeGadget:shape" );
static IECore::InternedString g_focusGadgetVisibleKey( "nodeGadget:focusGadgetVisible" );
static IECore::InternedString g_inputNoduleLabelsVisibleKey( "nodeGadget:inputNoduleLabelsVisible" );
static IECore::InternedString g_outputNoduleLabelsVisibleKey( "nodeGadget:outputNoduleLabelsVisible" );
static IECore::InternedString g_typeLabelVisibleKey( "nodeGadget:typeLabelVisible" );
static IECore::InternedString g_editingKey( "nodeGadget:editing" );
static IECore::InternedString g_badgesKey( "nodeGadget:badges" );
static IECore::InternedString g_iconKey( "icon" );
static IECore::InternedString g_iconScaleKey( "iconScale" );
static IECore::InternedString g_errorGadgetName( "__error" );

namespace
{

void resetFlatShaderState( const Style *style )
{
	style->renderSolidRectangle( Box2f( V2f( 0.0f ), V2f( 0.0f ) ) );
}

void drawFilledDisc( const Style *style, const V2f &center, float radius, const Color4f &color )
{
	resetFlatShaderState( style );
	glColor4f( color.r, color.g, color.b, color.a );
	glBegin( GL_TRIANGLE_FAN );
		glVertex2f( center.x, center.y );
		const int steps = 20;
		for( int i = 0; i <= steps; ++i )
		{
			const float a = 2.0f * (float)M_PI * i / steps;
			glVertex2f( center.x + cosf( a ) * radius, center.y + sinf( a ) * radius );
		}
	glEnd();
}

void drawRoundedOutline( const Style *style, const Box2f &box, float radius, float lineWidth, const Color4f &color )
{
	const float r = std::min( radius, std::min( box.size().x, box.size().y ) * 0.45f );
	resetFlatShaderState( style );
	glColor4f( color.r, color.g, color.b, color.a );
	GLfloat prevWidth = 1.0f;
	glGetFloatv( GL_LINE_WIDTH, &prevWidth );
	glEnable( GL_LINE_SMOOTH );
	glLineWidth( lineWidth );
	glBegin( GL_LINE_LOOP );
		const int cornerSteps = 6;
		const V2f centers[4] = {
			V2f( box.max.x - r, box.max.y - r ),
			V2f( box.min.x + r, box.max.y - r ),
			V2f( box.min.x + r, box.min.y + r ),
			V2f( box.max.x - r, box.min.y + r )
		};
		const float startAngles[4] = { 0.0f, (float)M_PI * 0.5f, (float)M_PI, (float)M_PI * 1.5f };
		for( int c = 0; c < 4; ++c )
		{
			for( int i = 0; i <= cornerSteps; ++i )
			{
				const float a = startAngles[c] + ( (float)M_PI * 0.5f ) * i / cornerSteps;
				glVertex2f( centers[c].x + cosf( a ) * r, centers[c].y + sinf( a ) * r );
			}
		}
	glEnd();
	glLineWidth( prevWidth );
}

void drawFilledRoundedBox( const Style *style, const Box2f &box, float radius, const Color4f &color )
{
	const float r = std::min( radius, std::min( box.size().x, box.size().y ) * 0.45f );
	resetFlatShaderState( style );
	glColor4f( color.r, color.g, color.b, color.a );
	glBegin( GL_TRIANGLE_FAN );
		glVertex2f( box.center().x, box.center().y );
		const int cornerSteps = 6;
		const V2f centers[4] = {
			V2f( box.max.x - r, box.max.y - r ),
			V2f( box.min.x + r, box.max.y - r ),
			V2f( box.min.x + r, box.min.y + r ),
			V2f( box.max.x - r, box.min.y + r )
		};
		const float startAngles[4] = { 0.0f, (float)M_PI * 0.5f, (float)M_PI, (float)M_PI * 1.5f };
		for( int c = 0; c < 4; ++c )
		{
			for( int i = 0; i <= cornerSteps; ++i )
			{
				const float a = startAngles[c] + ( (float)M_PI * 0.5f ) * i / cornerSteps;
				glVertex2f( centers[c].x + cosf( a ) * r, centers[c].y + sinf( a ) * r );
			}
		}
		glVertex2f( centers[0].x + r, centers[0].y );
	glEnd();
}

bool isLightStyle( const Style *style )
{
	const StandardStyle *s = IECore::runTimeCast<const StandardStyle>( style );
	if( !s )
	{
		return false;
	}
	const Color3f &bg = s->getColor( StandardStyle::BackgroundColor );
	return ( 0.2126f * bg.x + 0.7152f * bg.y + 0.0722f * bg.z ) > 0.5f;
}

void drawBadgeGlyph( const Style *style, const std::string &kind, const V2f &center, float r )
{
	const bool isLight = isLightStyle( style );
	const Color4f discBg = ( kind == "error" )
		? ( isLight ? Color4f( 0.831f, 0.247f, 0.227f, 1.0f ) : Color4f( 0.949f, 0.376f, 0.353f, 1.0f ) )
		: ( isLight ? Color4f( 0.890f, 0.906f, 0.929f, 1.0f ) : Color4f( 0.208f, 0.216f, 0.235f, 1.0f ) );
	const Color4f glyphInk = ( kind == "error" )
		? ( isLight ? Color4f( 1.0f, 1.0f, 1.0f, 1.0f ) : Color4f( 0.043f, 0.071f, 0.125f, 1.0f ) )
		: ( isLight ? Color4f( 0.263f, 0.294f, 0.349f, 1.0f ) : Color4f( 0.725f, 0.745f, 0.776f, 1.0f ) );

	if( kind == "compute" )
	{
		// Azure spinner arc (Board 2: Computing)
		resetFlatShaderState( style );
		GLfloat prevWidth = 1.0f;
		glGetFloatv( GL_LINE_WIDTH, &prevWidth );
		glEnable( GL_LINE_SMOOTH );
		glLineWidth( 1.8f );
		if( isLight )
		{
			glColor4f( 0.78f, 0.81f, 0.86f, 1.0f );
		}
		else
		{
			glColor4f( 0.22f, 0.24f, 0.27f, 1.0f );
		}
		glBegin( GL_LINE_LOOP );
			for( int i = 0; i < 16; ++i )
			{
				const float a = 2.0f * (float)M_PI * i / 16;
				glVertex2f( center.x + cosf( a ) * r * 0.72f, center.y + sinf( a ) * r * 0.72f );
			}
		glEnd();
		const StandardStyle *s = IECore::runTimeCast<const StandardStyle>( style );
		const Color3f accent = s ? s->getColor( StandardStyle::HighlightColor ) : Color3f( 0.353f, 0.635f, 0.941f );
		glColor4f( accent.x, accent.y, accent.z, 1.0f );
		glBegin( GL_LINE_STRIP );
			for( int i = 0; i <= 10; ++i )
			{
				const float a = (float)M_PI * 0.5f - ( (float)M_PI * 1.25f ) * i / 10;
				glVertex2f( center.x + cosf( a ) * r * 0.72f, center.y + sinf( a ) * r * 0.72f );
			}
		glEnd();
		glLineWidth( prevWidth );
		return;
	}

	drawFilledDisc( style, center, r, discBg );

	std::string textGlyph;
	if( kind == "error" )
	{
		textGlyph = "!";
	}
	else if( kind == "expr" )
	{
		textGlyph = "f";
	}
	else if( kind == "sheet" )
	{
		// Small 2x2 grid glyph
		const float s = r * 0.44f;
		resetFlatShaderState( style );
		glColor4f( glyphInk.r, glyphInk.g, glyphInk.b, glyphInk.a );
		GLfloat prevWidth = 1.0f;
		glGetFloatv( GL_LINE_WIDTH, &prevWidth );
		glLineWidth( 1.1f );
		glBegin( GL_LINE_LOOP );
			glVertex2f( center.x - s, center.y - s );
			glVertex2f( center.x + s, center.y - s );
			glVertex2f( center.x + s, center.y + s );
			glVertex2f( center.x - s, center.y + s );
		glEnd();
		glBegin( GL_LINES );
			glVertex2f( center.x - s, center.y );
			glVertex2f( center.x + s, center.y );
			glVertex2f( center.x, center.y - s );
			glVertex2f( center.x, center.y + s );
		glEnd();
		glLineWidth( prevWidth );
		return;
	}
	else if( kind == "anim" )
	{
		const float s = r * 0.46f;
		resetFlatShaderState( style );
		glColor4f( glyphInk.r, glyphInk.g, glyphInk.b, glyphInk.a );
		glBegin( GL_QUADS );
			glVertex2f( center.x, center.y + s );
			glVertex2f( center.x + s, center.y );
			glVertex2f( center.x, center.y - s );
			glVertex2f( center.x - s, center.y );
		glEnd();
		return;
	}
	else if( kind == "bypass" )
	{
		const float s = r * 0.48f;
		resetFlatShaderState( style );
		glColor4f( glyphInk.r, glyphInk.g, glyphInk.b, glyphInk.a );
		GLfloat prevWidth = 1.0f;
		glGetFloatv( GL_LINE_WIDTH, &prevWidth );
		glLineWidth( 1.2f );
		glBegin( GL_LINE_LOOP );
			for( int i = 0; i < 12; ++i )
			{
				const float a = 2.0f * (float)M_PI * i / 12;
				glVertex2f( center.x + cosf( a ) * s, center.y + sinf( a ) * s );
			}
		glEnd();
		glBegin( GL_LINES );
			glVertex2f( center.x - s * 0.7f, center.y - s * 0.7f );
			glVertex2f( center.x + s * 0.7f, center.y + s * 0.7f );
		glEnd();
		glLineWidth( prevWidth );
		return;
	}
	else if( kind == "ctx" )
	{
		textGlyph = "{}";
	}
	else if( kind == "ref" )
	{
		textGlyph = "R";
	}
	else if( kind == "lock" )
	{
		textGlyph = "L";
	}
	else if( kind == "cached" )
	{
		textGlyph = "*";
	}
	else
	{
		textGlyph = kind.substr( 0, 2 );
	}

	const float scale = ( textGlyph.size() > 1 ) ? 0.46f : 0.60f;
	const Box3f tb = style->textBound( Style::LabelText, textGlyph );
	glPushMatrix();
		glTranslatef(
			center.x - ( tb.min.x + tb.max.x ) * 0.5f * scale,
			center.y - ( tb.min.y + tb.max.y ) * 0.5f * scale,
			0.0f
		);
		glScalef( scale, scale, 1.0f );
		style->renderText( Style::LabelText, textGlyph, Style::NormalState, &glyphInk );
	glPopMatrix();
}

} // namespace

StandardNodeGadget::StandardNodeGadget( Gaffer::NodePtr node )
	: StandardNodeGadget( node, false )
{
}


// \todo - Needing an auxiliary argument here isn't great - it's overly tight binding with AuxiliaryNodeGadget,
// and it should be possible to make NodeGadget's independent of StandardNodeGadget.  The right solution is
// probably to move more functionality for dealing with Focus and such into NodeGadget, so that other Gadgets
// can optionally use it without needing to inherit from StandardNodeGadget
StandardNodeGadget::StandardNodeGadget( Gaffer::NodePtr node, bool auxiliary  )
	:	NodeGadget( node ),
		m_strikeThroughState( StrikeThroughState::Invisible ),
		m_labelsVisibleOnHover( true ),
		m_dragDestination( nullptr ),
		m_userColor( 0 ),
		m_oval( false ),
		m_auxiliary( auxiliary ),
		m_hasDefaultContents( true ),
		m_hovered( false ),
		m_editing( false ),
		m_focusGadget( new FocusGadget( this ) )
{

	// build our ui structure
	////////////////////////////////////////////////////////

	LinearContainerPtr contentsColumn = new LinearContainer(
		"contentsColumn",
		LinearContainer::Y,
		LinearContainer::Centre,
		0.0f,
		LinearContainer::Decreasing
	);

	LinearContainerPtr contentsRow = new LinearContainer(
		"paddingRow",
		LinearContainer::X,
		LinearContainer::Centre,
		0.5f
	);

	IndividualContainerPtr iconContainer = new IndividualContainer();
	iconContainer->setName( "iconContainer" );
	contentsRow->addChild( iconContainer );

	IndividualContainerPtr contentsContainer = new IndividualContainer();
	contentsContainer->setName( "contentsContainer" );
	contentsRow->addChild( contentsContainer );

	SpacerGadgetPtr badgeSpacer = new SpacerGadget( Box3f( V3f( 0 ), V3f( 0 ) ) );
	badgeSpacer->setName( "badgeSpacer" );
	contentsRow->addChild( badgeSpacer );

	contentsColumn->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( g_defaultMinWidth, 0, 0 ) ) ) );
	contentsColumn->addChild( contentsRow );
	contentsColumn->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( g_defaultMinWidth, 0, 0 ) ) ) );


	if( auxiliary )
	{
		addChild( contentsColumn );
	}
	else
	{
		// four containers for nodules - one each for the top, bottom, left and right.
		// these contain spacers at either end to prevent nodules being placed in
		// the corners of the node gadget, and also to guarantee a minimum width for the
		// vertical containers and a minimum height for the horizontal ones.

		LinearContainerPtr topNoduleContainer = new LinearContainer( "topNoduleContainer", LinearContainer::X );
		LinearContainerPtr bottomNoduleContainer = new LinearContainer( "bottomNoduleContainer", LinearContainer::X );
		LinearContainerPtr leftNoduleContainer = new LinearContainer( "leftNoduleContainer", LinearContainer::Y, LinearContainer::Centre, 0.0f, LinearContainer::Decreasing );
		LinearContainerPtr rightNoduleContainer = new LinearContainer( "rightNoduleContainer", LinearContainer::Y, LinearContainer::Centre, 0.0f, LinearContainer::Decreasing );

		topNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 2, 1, 0 ) ) ) );
		topNoduleContainer->addChild( new NoduleLayout( node, "top" ) );
		topNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 2, 1, 0 ) ) ) );

		bottomNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 2, 1, 0 ) ) ) );
		bottomNoduleContainer->addChild( new NoduleLayout( node, "bottom" ) );
		bottomNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 2, 1, 0 ) ) ) );

		leftNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 1, 0.2, 0 ) ) ) );
		leftNoduleContainer->addChild( new NoduleLayout( node, "left" ) );
		leftNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 1, 0.2, 0 ) ) ) );

		rightNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 1, 0.2, 0 ) ) ) );
		rightNoduleContainer->addChild( new NoduleLayout( node, "right" ) );
		rightNoduleContainer->addChild( new SpacerGadget( Box3f( V3f( 0 ), V3f( 1, 0.2, 0 ) ) ) );

		// column - this is our outermost structuring container

		LinearContainerPtr column = new LinearContainer(
			"column",
			LinearContainer::Y,
			LinearContainer::Centre,
			0.0f,
			LinearContainer::Decreasing
		);

		column->addChild( topNoduleContainer );

		LinearContainerPtr row = new LinearContainer(
			"row",
			LinearContainer::X,
			LinearContainer::Centre,
			0.0f
		);

		column->addChild( row );

		// central row - this holds our main contents, with the
		// nodule containers surrounding it.

		row->addChild( leftNoduleContainer );


		row->addChild( contentsColumn );
		row->addChild( rightNoduleContainer );
		column->addChild( bottomNoduleContainer );

		addChild( column );
	}

	updateDefaultContents();

	// connect to the signals we need in order to operate
	////////////////////////////////////////////////////////

	node->errorSignal().connect( boost::bind( &StandardNodeGadget::error, this, ::_1, ::_2, ::_3 ) );
	node->plugDirtiedSignal().connect( boost::bind( &StandardNodeGadget::plugDirtied, this, ::_1 ) );
	node->nameChangedSignal().connect( boost::bind( &StandardNodeGadget::updateDefaultContents, this ) );

	dragEnterSignal().connect( boost::bind( &StandardNodeGadget::dragEnter, this, ::_1, ::_2 ) );
	dragMoveSignal().connect( boost::bind( &StandardNodeGadget::dragMove, this, ::_1, ::_2 ) );
	dragLeaveSignal().connect( boost::bind( &StandardNodeGadget::dragLeave, this, ::_1, ::_2 ) );
	dropSignal().connect( boost::bind( &StandardNodeGadget::drop, this, ::_1, ::_2 ) );
	enterSignal().connect( boost::bind( &StandardNodeGadget::nodeEnter, this, ::_1, ::_2 ) );
	leaveSignal().connect( boost::bind( &StandardNodeGadget::nodeLeave, this, ::_1, ::_2 ) );
	noduleAddedSignal().connect( boost::bind( &StandardNodeGadget::noduleAdded, this, ::_2 ) );

	for( int e = FirstEdge; e <= LastEdge; e++ )
	{
		NoduleLayout *l = noduleLayout( (Edge)e );
		if( l )
		{
			l->enterSignal().connect( boost::bind( &StandardNodeGadget::enter, this, ::_1 ) );
			l->leaveSignal().connect( boost::bind( &StandardNodeGadget::leave, this, ::_1 ) );
		}
	}

	Metadata::nodeValueChangedSignal( node.get() ).connect( boost::bind( &StandardNodeGadget::nodeMetadataChanged, this, ::_2 ) );

	// do our first update
	////////////////////////////////////////////////////////

	updateUserColor();
	updateAccentColor();
	updateMinWidth();
	updatePadding();
	updateIcon();
	updateShape();
	updateFocusGadgetVisibility();
	applyNoduleLabelVisibilityMetadata();
	updateEditing();
	updateBadges();
	updateBadgeSpacer();
}

StandardNodeGadget::~StandardNodeGadget()
{
}

Imath::Box3f StandardNodeGadget::bound() const
{
	Box3f b = getChild<Gadget>( 1 )->bound();

	// cheat a little - shave a bit off to make it possible to
	// select the node by having the drag region cover only the
	// background frame, and not the full extent of the nodules.
	b.min += V3f( g_borderWidth, g_borderWidth, 0 );
	b.max -= V3f( g_borderWidth, g_borderWidth, 0 );

	return b;
}

void StandardNodeGadget::renderLayer( Layer layer, const Style *style, RenderReason reason ) const
{
	NodeGadget::renderLayer( layer, style, reason );

	const StandardStyle *standardStyle = IECore::runTimeCast<const StandardStyle>( style );
	const bool ringMode = standardStyle && standardStyle->getNodeHighlightMode() == StandardStyle::NodeHighlightMode::Ring;

	switch( layer )
	{
		case GraphLayer::Nodes :
		{
			// decide what state we're rendering in
			Style::State state = getHighlighted() ? Style::HighlightedState : ( m_active ? Style::NormalState : Style::DisabledState );

			// draw our background frame
			const Box3f b = bound();
			float borderWidth = g_borderWidth;
			if( m_oval )
			{
				const V3f s = b.size();
				borderWidth = std::min( s.x, s.y ) / 2.0f;
			}

			const bool isLight = isLightStyle( style );

			// Box / SubGraph stacked-card silhouette behind main card (Board 1 & Board 3)
			if( ringMode && !m_oval && !isSelectionRender( reason ) && IECore::runTimeCast<const Gaffer::SubGraph>( node() ) )
			{
				const Box2f outer( V2f( b.min.x, b.min.y ), V2f( b.max.x, b.max.y ) );
				const Color4f backCard2 = isLight
					? Color4f( 0.902f, 0.918f, 0.941f, 1.0f )
					: Color4f( 0.133f, 0.137f, 0.149f, 1.0f );
				const Color4f backCard1 = isLight
					? Color4f( 0.933f, 0.945f, 0.961f, 1.0f )
					: Color4f( 0.149f, 0.153f, 0.165f, 1.0f );
				const Color3f &nb = standardStyle->getColor( StandardStyle::NodeBorderColor );
				const Color4f backBorder( nb.x, nb.y, nb.z, 0.85f );
				const Box2f card2( outer.min + V2f( 0.72f, -0.36f ), outer.max + V2f( 0.72f, -0.36f ) );
				drawFilledRoundedBox( style, card2, 0.78f, backCard2 );
				drawRoundedOutline( style, card2, 0.78f, 1.0f, backBorder );
				const Box2f card1( outer.min + V2f( 0.36f, -0.18f ), outer.max + V2f( 0.36f, -0.18f ) );
				drawFilledRoundedBox( style, card1, 0.78f, backCard1 );
				drawRoundedOutline( style, card1, 0.78f, 1.0f, backBorder );
			}

			Color3f hoverColor;
			const Color3f *frameColor = userColor();
			if( ringMode && m_hovered && !isSelectionRender( reason ) && state != Style::DisabledState )
			{
				const Color3f base = frameColor ? *frameColor : standardStyle->getColor( StandardStyle::RaisedColor );
				hoverColor = isLight ? ( base - Color3f( 0.032f ) ) : ( base + Color3f( 0.032f ) );
				frameColor = &hoverColor;
			}

			style->renderNodeFrame(
				Box2f( V2f( b.min.x, b.min.y ) + V2f( borderWidth ), V2f( b.max.x, b.max.y ) - V2f( borderWidth ) ),
				borderWidth,
				state,
				frameColor
			);

			// Houdini-inspired subtle left category accent bar (opt-in via nodeGadget:accentColor)
			if( ringMode && !m_oval && m_accentColor && !isSelectionRender( reason ) )
			{
				const float barLeft = b.min.x + 0.14f;
				const float barRight = b.min.x + 0.48f;
				const float barPadY = 0.36f;
				if( b.max.y - b.min.y > 2.0f * barPadY + 0.2f )
				{
					const Color3f &ac = *m_accentColor;
					const float alpha = ( m_strikeThroughState != StrikeThroughState::Invisible ) ? 0.40f : ( m_active ? 0.92f : 0.68f );
					drawFilledRoundedBox(
						style,
						Box2f( V2f( barLeft, b.min.y + barPadY ), V2f( barRight, b.max.y - barPadY ) ),
						0.15f,
						Color4f( ac.x, ac.y, ac.z, alpha )
					);
				}
			}

			break;
		}
		case GraphLayer::Highlighting :
		{
			const Box3f b = bound();

			if( m_strikeThroughState != StrikeThroughState::Invisible && !isSelectionRender( reason ) )
			{
				if( ringMode && !m_oval )
				{
					// Board 2 Disabled / Bypassed: 45-degree neutral white@14% hatch,
					// dashed vertical pass-through line, dimmed horizontal strikethrough, and bypass badge.
					const Box2f inner( V2f( b.min.x + 0.15f, b.min.y + 0.15f ), V2f( b.max.x - 0.15f, b.max.y - 0.15f ) );
					const float h = inner.size().y;
					const float step = 1.05f;

					const bool isLight = isLightStyle( style );
					resetFlatShaderState( style );
					GLfloat prevWidth = 1.0f;
					glGetFloatv( GL_LINE_WIDTH, &prevWidth );
					glEnable( GL_LINE_SMOOTH );
					glLineWidth( 1.25f );
					if( isLight )
					{
						glColor4f( 0.15f, 0.18f, 0.22f, 0.10f );
					}
					else
					{
						glColor4f( 1.0f, 1.0f, 1.0f, 0.11f );
					}
					glBegin( GL_LINES );
						for( float x = inner.min.x - h; x < inner.max.x; x += step )
						{
							float x0 = x;
							float y0 = inner.min.y;
							float x1 = x + h;
							float y1 = inner.max.y;
							if( x0 < inner.min.x )
							{
								y0 += ( inner.min.x - x0 );
								x0 = inner.min.x;
							}
							if( x1 > inner.max.x )
							{
								y1 -= ( x1 - inner.max.x );
								x1 = inner.max.x;
							}
							if( x0 < x1 && y0 < y1 )
							{
								glVertex2f( x0, y0 );
								glVertex2f( x1, y1 );
							}
						}
					glEnd();

					// Dashed vertical pass-through wire through center
					const float cx = b.center().x;
					const Color3f &passColor = standardStyle->getColor(
						m_strikeThroughState == StrikeThroughState::Dynamic
							? StandardStyle::BypassLineDynamicColor
							: StandardStyle::BypassLineActiveColor
					);
					glLineWidth( 1.6f );
					glColor4f( passColor.x, passColor.y, passColor.z, 0.72f );
					const float dashStep = 0.65f;
					glBegin( GL_LINES );
						for( float y = b.min.y + 0.2f; y < b.max.y - 0.2f; y += dashStep * 1.8f )
						{
							glVertex2f( cx, y );
							glVertex2f( cx, std::min( y + dashStep, b.max.y - 0.2f ) );
						}
					glEnd();

					// Subtle horizontal strikethrough strictly across name text (not icon or bypass badge)
					const Box3f cb = contentsContainer()->transformedBound( this );
					if( !cb.isEmpty() )
					{
						const float strikeY = cb.max.y - ( cb.size().y * 0.28f );
						glLineWidth( 1.2f );
						if( isLight )
						{
							glColor4f( 0.353f, 0.384f, 0.439f, 0.72f );
						}
						else
						{
							glColor4f( 0.635f, 0.651f, 0.678f, 0.72f );
						}
						glBegin( GL_LINES );
							glVertex2f( cb.min.x, strikeY );
							glVertex2f( cb.max.x, strikeY );
						glEnd();
					}

					glLineWidth( prevWidth );
				}
				else
				{
					/// \todo Replace renderLine() with a specific method (renderNodeStrikeThrough?) on the Style class
					/// so that styles can do customised drawing based on knowledge of what is being drawn.
					Imath::Color4f c;
					if( standardStyle )
					{
						const Color3f &sc = standardStyle->getColor(
							m_strikeThroughState == StrikeThroughState::Static
								? ( m_active ? StandardStyle::BypassLineActiveColor : StandardStyle::BypassLineColor )
								: StandardStyle::BypassLineDynamicColor
						);
						c = Color4f( sc.x, sc.y, sc.z, 1.0f );
					}
					else if( m_strikeThroughState == StrikeThroughState::Static )
					{
						c = m_active ? Color4f( 0.1f, 0.1f, 0.1f, 1.0f ) : Color4f( 0.2f, 0.2f, 0.2f, 1.0f );
					}
					else
					{
						c = Color4f( 240 / 255.0, 220 / 255.0, 40 / 255.0, 1.0f );
					}

					style->renderLine(
						IECore::LineSegment3f( V3f( b.min.x, b.min.y, 0 ), V3f( b.max.x, b.max.y, 0 ) ),
						0.5f, &c
					);
				}
			}

			if( ringMode && !m_oval && !isSelectionRender( reason ) )
			{
				const bool isLight = isLightStyle( style );
				const ErrorGadget *err = errorGadget();
				const bool hasError = err && err->hasErrors();

				// Error red ring + inline error callout strip
				if( hasError )
				{
					const Color4f errRing = isLight ? Color4f( 0.831f, 0.247f, 0.227f, 1.0f ) : Color4f( 0.949f, 0.376f, 0.353f, 1.0f );
					const Box2f errBox( V2f( b.min.x - 0.22f, b.min.y - 0.22f ), V2f( b.max.x + 0.22f, b.max.y + 0.22f ) );
					drawFilledRoundedBox( style, errBox, 0.90f, Color4f( errRing.r, errRing.g, errRing.b, 0.07f ) );
					drawRoundedOutline( style, errBox, 0.90f, 2.0f, errRing );

					const std::string summary = err->firstErrorSummary();
					if( !summary.empty() && standardStyle->pixelSize() < 0.26f )
					{
						const float txtScale = 0.62f;
						const Box3f tb = style->textBound( Style::BodyText, summary );
						const Box3f cb = style->characterBound( Style::BodyText );
						const float padX = 0.85f;
						const float padY = 0.45f;
						const float stripLeft = b.max.x + 0.75f;
						const float stripH = cb.size().y * txtScale + 2.0f * padY;
						const float stripY0 = b.center().y - stripH * 0.5f;
						const Box2f stripBox(
							V2f( stripLeft, stripY0 ),
							V2f( stripLeft + tb.size().x * txtScale + 2.0f * padX, stripY0 + stripH )
						);
						const Color4f stripBg = isLight
							? Color4f( 0.988f, 0.910f, 0.906f, 0.97f )
							: Color4f( 0.227f, 0.114f, 0.110f, 0.96f );
						drawFilledRoundedBox( style, stripBox, 0.45f, stripBg );
						drawRoundedOutline( style, stripBox, 0.45f, 1.15f, Color4f( errRing.r, errRing.g, errRing.b, 0.85f ) );

						const Color4f errTextColor = isLight
							? Color4f( 0.620f, 0.137f, 0.118f, 1.0f )
							: Color4f( 1.0f, 0.851f, 0.839f, 1.0f );
						glPushMatrix();
							glTranslatef( stripLeft + padX - tb.min.x * txtScale, stripY0 + padY - cb.min.y * txtScale, 0.0f );
							glScalef( txtScale, txtScale, 1.0f );
							style->renderText( Style::BodyText, summary, Style::NormalState, &errTextColor );
						glPopMatrix();
					}
				}

				// Monochrome badge rail inside right edge (max 3 + "+N")
				std::vector<std::string> rail;
				if( hasError )
				{
					rail.push_back( "error" );
				}
				if( m_strikeThroughState != StrikeThroughState::Invisible )
				{
					rail.push_back( "bypass" );
				}
				for( const auto &badge : m_badges )
				{
					if( badge != "error" && badge != "bypass" )
					{
						rail.push_back( badge );
					}
				}

				const bool isSubGraph = IECore::runTimeCast<const Gaffer::SubGraph>( node() ) != nullptr;
				float rightCursor = b.max.x - 1.15f;
				const float cy = b.center().y;

				if( isSubGraph )
				{
					// Crisp [>] enter-box chevron button on right edge (Board 1: Box)
					const Box2f chevBox( V2f( rightCursor - 0.55f, cy - 0.62f ), V2f( rightCursor + 0.55f, cy + 0.62f ) );
					const Color4f chevBg = isLight
						? Color4f( 0.890f, 0.906f, 0.929f, 1.0f )
						: Color4f( 0.208f, 0.216f, 0.235f, 1.0f );
					drawFilledRoundedBox( style, chevBox, 0.32f, chevBg );
					resetFlatShaderState( style );
					GLfloat prevW = 1.0f;
					glGetFloatv( GL_LINE_WIDTH, &prevW );
					glEnable( GL_LINE_SMOOTH );
					glLineWidth( 1.4f );
					if( isLight )
					{
						glColor4f( 0.263f, 0.294f, 0.349f, 1.0f );
					}
					else
					{
						glColor4f( 0.725f, 0.745f, 0.776f, 1.0f );
					}
					glBegin( GL_LINE_STRIP );
						glVertex2f( rightCursor - 0.16f, cy + 0.26f );
						glVertex2f( rightCursor + 0.18f, cy );
						glVertex2f( rightCursor - 0.16f, cy - 0.26f );
					glEnd();
					glLineWidth( prevW );
					rightCursor -= 1.45f;
				}

				if( !rail.empty() )
				{
					const float badgeR = 0.60f;
					const float badgeStep = 1.40f;
					const size_t maxShown = 3;
					const size_t shownCount = std::min( rail.size(), maxShown );
					for( size_t i = 0; i < shownCount; ++i )
					{
						drawBadgeGlyph( style, rail[i], V2f( rightCursor, cy ), badgeR );
						rightCursor -= badgeStep;
					}
					if( rail.size() > maxShown )
					{
						const std::string overflow = "+" + std::to_string( rail.size() - maxShown );
						const Color4f mutedInk = isLight
							? Color4f( 0.353f, 0.384f, 0.439f, 1.0f )
							: Color4f( 0.635f, 0.651f, 0.678f, 1.0f );
						const float ovScale = 0.55f;
						const Box3f tb = style->textBound( Style::LabelText, overflow );
						glPushMatrix();
							glTranslatef( rightCursor - tb.size().x * ovScale * 0.5f, cy - tb.size().y * ovScale * 0.5f, 0.0f );
							glScalef( ovScale, ovScale, 1.0f );
							style->renderText( Style::LabelText, overflow, Style::NormalState, &mutedInk );
						glPopMatrix();
					}
				}

				// Numeric bookmark chip on top-left corner (Board 2: Bookmarked)
				{
					const int bookmark = MetadataAlgo::numericBookmark( node() );
					if( bookmark > 0 )
					{
						const Box2f chipBox( V2f( b.min.x - 0.35f, b.max.y - 0.55f ), V2f( b.min.x + 0.85f, b.max.y + 0.65f ) );
						const Color4f chipBg = isLight
							? Color4f( 0.933f, 0.945f, 0.961f, 1.0f )
							: Color4f( 0.208f, 0.216f, 0.235f, 1.0f );
						const Color4f chipBorder = isLight
							? Color4f( 0.720f, 0.750f, 0.800f, 1.0f )
							: Color4f( 0.290f, 0.302f, 0.325f, 1.0f );
						drawFilledRoundedBox( style, chipBox, 0.25f, chipBg );
						drawRoundedOutline( style, chipBox, 0.25f, 1.0f, chipBorder );
						const std::string numStr = std::to_string( bookmark );
						const float numScale = 0.58f;
						const Box3f tb = style->textBound( Style::LabelText, numStr );
						const Color3f &fg = standardStyle->getColor( StandardStyle::ForegroundColor );
						const Color4f numInk( fg.x, fg.y, fg.z, 1.0f );
						glPushMatrix();
							glTranslatef(
								chipBox.center().x - ( tb.min.x + tb.max.x ) * 0.5f * numScale,
								chipBox.center().y - ( tb.min.y + tb.max.y ) * 0.5f * numScale,
								0.0f
							);
							glScalef( numScale, numScale, 1.0f );
							style->renderText( Style::LabelText, numStr, Style::NormalState, &numInk );
						glPopMatrix();
					}
				}

				// Floating outlined azure EDIT pill (Board 2: Being edited / Focus + edited)
				if( m_editing )
				{
					const bool hasFocus = node()->ancestor<ScriptNode>() && node()->ancestor<ScriptNode>()->getFocus() == node();
					const std::string label = "EDIT";
					const float textScale = 0.65f;
					const Box3f rawTB = style->textBound( Style::LabelText, label );
					const Box3f rawCB = style->characterBound( Style::LabelText );
					const float textW = rawTB.size().x * textScale;
					const float textH = rawCB.size().y * textScale;
					const float padX = 0.55f;
					const float padY = 0.32f;
					const float iconW = 0.78f;
					const float iconGap = 0.32f;
					const float pillW = padX + iconW + iconGap + textW + padX;
					const float pillH = textH + 2.0f * padY;

					float pillLeft = b.min.x + 0.15f;
					if( hasFocus && standardStyle->getNodeFocusMode() == StandardStyle::NodeFocusMode::Badge )
					{
						// Stack cleanly to the right of the FOCUS pill
						const Box3f focusTB = style->textBound( Style::LabelText, "FOCUS" );
						pillLeft += 0.6f + 1.05f + 0.35f + focusTB.size().x * 0.68f + 0.6f + 0.45f;
					}
					const float pillBottom = b.max.y + 0.45f;
					const Box2f pillBox( V2f( pillLeft, pillBottom ), V2f( pillLeft + pillW, pillBottom + pillH ) );
					const Color3f &accent = standardStyle->getColor( StandardStyle::HighlightColor );
					const Color4f accent4( accent.x, accent.y, accent.z, 1.0f );
					const Color4f pillBg = isLight
						? Color4f( 0.973f, 0.976f, 0.984f, 0.96f )
						: Color4f( 0.110f, 0.114f, 0.125f, 0.96f );

					drawFilledRoundedBox( style, pillBox, 0.42f, pillBg );
					drawRoundedOutline( style, pillBox, 0.42f, 1.35f, accent4 );

					// Crisp mini pencil glyph
					const float px = pillLeft + padX + iconW * 0.5f;
					const float py = pillBottom + pillH * 0.5f;
					resetFlatShaderState( style );
					GLfloat prevW = 1.0f;
					glGetFloatv( GL_LINE_WIDTH, &prevW );
					glEnable( GL_LINE_SMOOTH );
					glLineWidth( 1.3f );
					glColor4f( accent.x, accent.y, accent.z, 1.0f );
					glBegin( GL_LINES );
						glVertex2f( px - 0.28f, py - 0.28f );
						glVertex2f( px + 0.28f, py + 0.28f );
					glEnd();
					glLineWidth( prevW );

					glPushMatrix();
						glTranslatef( pillLeft + padX + iconW + iconGap - rawTB.min.x * textScale, pillBottom + padY, 0.0f );
						glScalef( textScale, textScale, 1.0f );
						style->renderText( Style::LabelText, label, Style::NormalState, &accent4 );
					glPopMatrix();
				}
			}

			break;
		}
		case GraphLayer::OverBackdrops :
		{
			if( isSelectionRender( reason ) )
			{
				break; // Focus highlight not selectable
			}
			if( node()->ancestor<ScriptNode>()->getFocus() != node() )
			{
				break;
			}

			Box3f b = bound();
			float borderWidth = 0;

			if( m_oval )
			{
				const V3f s = b.size();
				borderWidth = std::min( s.x, s.y ) / 2.0f;
				b.min += V3f( borderWidth );
				b.max -= V3f( borderWidth );
			}

			style->renderNodeFocusRegion(
				Box2f( V2f( b.min.x, b.min.y ), V2f( b.max.x, b.max.y ) ),
				borderWidth + focusBorderWidth()
			);

			break;
		}
		default :
			break;
	}
}

float StandardNodeGadget::focusBorderWidth() const
{
	return 0.8;
}

void StandardNodeGadget::setHighlighted( bool highlighted )
{
	NodeGadget::setHighlighted( highlighted );
	updateTextDimming();
}

void StandardNodeGadget::updateFromContextTracker( const ContextTracker *contextTracker )
{
	NodeGadget::updateFromContextTracker( contextTracker );
	updateTextDimming();
	if( contextTracker->isTracked( node() ) )
	{
		if( auto dependencyNode = IECore::runTimeCast<DependencyNode>( node() ) )
		{
			m_nodeEnabledInContextTracker = contextTracker->isEnabled( dependencyNode );
		}
		else
		{
			m_nodeEnabledInContextTracker = true;
		}
	}
	else
	{
		m_nodeEnabledInContextTracker = std::nullopt;
	}
	updateStrikeThroughState();
	if( auto g = errorGadget( /* createIfMissing = */ false ) )
	{
		g->removeStaleErrors( contextTracker );
	}
	updateBadgeSpacer();
}

void StandardNodeGadget::updateTextDimming()
{
	const StandardStyle *standardStyle = IECore::runTimeCast<const StandardStyle>( style() );
	const bool ringMode = standardStyle && standardStyle->getNodeHighlightMode() == StandardStyle::NodeHighlightMode::Ring;
	const bool dimmed = !( m_active || getHighlighted() ) || ( ringMode && m_strikeThroughState != StrikeThroughState::Invisible );
	if( auto text = IECore::runTimeCast<TextGadget>( getContents() ) )
	{
		text->setDimmed( dimmed );
	}
	else if( auto container = IECore::runTimeCast<LinearContainer>( getContents() ) )
	{
		if( auto nameText = container->getChild<TextGadget>( 0 ) )
		{
			nameText->setDimmed( dimmed );
		}
	}
}

void StandardNodeGadget::updateDefaultContents()
{
	if( !m_hasDefaultContents )
	{
		return;
	}

	bool showTypeLabel = false;
	if( IECore::ConstBoolDataPtr d = Metadata::value<IECore::BoolData>( node(), g_typeLabelVisibleKey ) )
	{
		showTypeLabel = d->readable();
	}

	std::string typeLabel;
	if( showTypeLabel )
	{
		typeLabel = node()->typeName();
		const size_t colonPos = typeLabel.rfind( ':' );
		if( colonPos != std::string::npos )
		{
			typeLabel = typeLabel.substr( colonPos + 1 );
		}

		if( const auto *subGraph = IECore::runTimeCast<const Gaffer::SubGraph>( node() ) )
		{
			size_t childNodeCount = 0;
			for( Node::Iterator it( subGraph ); !it.done(); ++it )
			{
				++childNodeCount;
			}
			typeLabel = typeLabel + " - " + std::to_string( childNodeCount ) + ( childNodeCount == 1 ? " node" : " nodes" );
		}
		else if( typeLabel.find( "Shader" ) != std::string::npos || typeLabel.find( "Light" ) != std::string::npos )
		{
			if( const auto *namePlug = node()->getChild<StringPlug>( "name" ) )
			{
				if( !namePlug->getInput() )
				{
					const std::string shaderName = namePlug->getValue();
					if( !shaderName.empty() )
					{
						const size_t sepPos = shaderName.find_last_of( "/:" );
						typeLabel = sepPos != std::string::npos ? shaderName.substr( sepPos + 1 ) : shaderName;
					}
				}
			}
		}
	}

	if( showTypeLabel && !typeLabel.empty() && typeLabel != node()->getName().string() )
	{
		LinearContainerPtr column = new LinearContainer(
			"defaultContents",
			LinearContainer::Y,
			LinearContainer::Min,
			0.22f,
			LinearContainer::Decreasing
		);
		column->addChild( new NameGadget( node() ) );
		TextGadgetPtr subtitle = new TextGadget( typeLabel );
		subtitle->setTextType( Style::BodyText );
		subtitle->setTransform( M44f().scale( V3f( 0.72f ) ) );
		const Style *activeStyle = style() ? style() : Style::getDefaultStyle().get();
		const Color4f subtitleColor = isLightStyle( activeStyle )
			? Color4f( 0.365f, 0.400f, 0.459f, 1.0f )
			: Color4f( 0.565f, 0.596f, 0.651f, 1.0f );
		subtitle->setColor( subtitleColor );
		column->addChild( subtitle );
		contentsContainer()->setChild( column );
	}
	else
	{
		contentsContainer()->setChild( new NameGadget( node() ) );
	}

	updateTextDimming();
}

unsigned StandardNodeGadget::layerMask() const
{
	return GraphLayer::Nodes | GraphLayer::Highlighting | GraphLayer::OverBackdrops;
}

Imath::Box3f StandardNodeGadget::renderBound() const
{
	Box3f b = bound();
	float padRight = g_maxFocusWidth;
	float padTop = g_maxFocusWidth;
	if( const ErrorGadget *err = errorGadget(); err && err->hasErrors() )
	{
		// Leave ample room for inline error strip on the right
		padRight = 45.0f;
	}
	if( m_editing )
	{
		padTop = std::max( padTop, 3.0f );
	}
	return Box3f(
		b.min - V3f( g_maxFocusWidth, g_maxFocusWidth, 0.f ),
		b.max + V3f( padRight, padTop, 0.f )
	);
}

const Imath::Color3f *StandardNodeGadget::userColor() const
{
	return m_userColor ? &m_userColor.value() : nullptr;
}

Nodule *StandardNodeGadget::nodule( const Gaffer::Plug *plug )
{
	for( int e = FirstEdge; e <= LastEdge; e++ )
	{
		NoduleLayout *l = noduleLayout( (Edge)e );
		if( l )
		{
			if( Nodule *n = l->nodule( plug ) )
			{
				return n;
			}
		}
	}
	return nullptr;
}

const Nodule *StandardNodeGadget::nodule( const Gaffer::Plug *plug ) const
{
	// naughty cast is better than repeating the above logic.
	return const_cast<StandardNodeGadget *>( this )->nodule( plug );
}

Imath::V3f StandardNodeGadget::connectionTangent( const ConnectionCreator *creator ) const
{
	if( m_auxiliary )
	{
		return V3f( 0, 0, 0 );
	}

	if( noduleContainer( LeftEdge )->isAncestorOf( creator ) )
	{
		return V3f( -1, 0, 0 );
	}
	else if( noduleContainer( RightEdge )->isAncestorOf( creator ) )
	{
		return V3f( 1, 0, 0 );
	}
	else if( noduleContainer( TopEdge )->isAncestorOf( creator ) )
	{
		return V3f( 0, 1, 0 );
	}
	else
	{
		return V3f( 0, -1, 0 );
	}
}

LinearContainer *StandardNodeGadget::noduleContainer( Edge edge )
{
	if( m_auxiliary )
	{
		return nullptr;
	}

	Gadget *column = getChild<Gadget>( 1 );

	if( edge == TopEdge )
	{
		return column->getChild<LinearContainer>( 0 );
	}
	else if( edge == BottomEdge )
	{
		return column->getChild<LinearContainer>( 2 );
	}

	Gadget *row = column->getChild<Gadget>( 1 );
	if( edge == LeftEdge )
	{
		return row->getChild<LinearContainer>( 0 );
	}
	else
	{
		return row->getChild<LinearContainer>( 2 );
	}
}

const LinearContainer *StandardNodeGadget::noduleContainer( Edge edge ) const
{
	return const_cast<StandardNodeGadget *>( this )->noduleContainer( edge );
}

NoduleLayout *StandardNodeGadget::noduleLayout( Edge edge )
{
	return m_auxiliary ? nullptr : noduleContainer( edge )->getChild<NoduleLayout>( 1 );
}

const NoduleLayout *StandardNodeGadget::noduleLayout( Edge edge ) const
{
	return m_auxiliary ? nullptr : noduleContainer( edge )->getChild<NoduleLayout>( 1 );
}

LinearContainer *StandardNodeGadget::contentsColumn()
{
	if( m_auxiliary )
	{
		return getChild<LinearContainer>( 1 );
	}
	else
	{
		return getChild<Gadget>( 1 ) // column
			->getChild<Gadget>( 1 ) // row
			->getChild<LinearContainer>( 1 )
		;
	}
}

const LinearContainer *StandardNodeGadget::contentsColumn() const
{
	return const_cast<StandardNodeGadget *>( this )->contentsColumn();
}

LinearContainer *StandardNodeGadget::paddingRow()
{
	return contentsColumn()->getChild<LinearContainer>( 1 );
}

const LinearContainer *StandardNodeGadget::paddingRow() const
{
	return const_cast<StandardNodeGadget *>( this )->paddingRow();
}

IndividualContainer *StandardNodeGadget::iconContainer()
{
	return paddingRow()->getChild<IndividualContainer>( 0 );
}

const IndividualContainer *StandardNodeGadget::iconContainer() const
{
	return paddingRow()->getChild<IndividualContainer>( 0 );
}

IndividualContainer *StandardNodeGadget::contentsContainer()
{
	return paddingRow()->getChild<IndividualContainer>( 1 );
}

const IndividualContainer *StandardNodeGadget::contentsContainer() const
{
	return paddingRow()->getChild<IndividualContainer>( 1 );
}

void StandardNodeGadget::setContents( GadgetPtr contents )
{
	m_hasDefaultContents = false;
	contentsContainer()->setChild( contents );
}

Gadget *StandardNodeGadget::getContents()
{
	return contentsContainer()->getChild();
}

const Gadget *StandardNodeGadget::getContents() const
{
	return contentsContainer()->getChild();
}

void StandardNodeGadget::setEdgeGadget( Edge edge, GadgetPtr gadget )
{
	if( m_auxiliary )
	{
		return;
	}

	GadgetPtr previous = getEdgeGadget( edge );
	if( previous == gadget )
	{
		return;
	}

	if( IECore::runTimeCast<Nodule>( gadget ) )
	{
		throw IECore::Exception( "End Gadget can not be a Nodule." );
	}

	LinearContainer *c = noduleContainer( edge );

	GadgetPtr spacer = boost::static_pointer_cast<Gadget>( c->children().back() );
	c->removeChild( spacer );
	if( previous )
	{
		c->removeChild( previous );
	}
	if( gadget )
	{
		c->addChild( gadget );
	}
	c->addChild( spacer );
}

Gadget *StandardNodeGadget::getEdgeGadget( Edge edge )
{
	if( m_auxiliary )
	{
		return nullptr;
	}

	LinearContainer *c = noduleContainer( edge );
	const size_t s = c->children().size();
	if( s != 4 )
	{
		return nullptr;
	}

	return c->getChild<Gadget>( s - 2 );
}

const Gadget *StandardNodeGadget::getEdgeGadget( Edge edge ) const
{
	if( m_auxiliary )
	{
		return nullptr;
	}

	const LinearContainer *c = noduleContainer( edge );
	return c->getChild<Gadget>( c->children().size() - 1 );
}

void StandardNodeGadget::setLabelsVisibleOnHover( bool labelsVisible )
{
	m_labelsVisibleOnHover = labelsVisible;
}

bool StandardNodeGadget::getLabelsVisibleOnHover() const
{
	return m_labelsVisibleOnHover;
}

void StandardNodeGadget::plugDirtied( const Gaffer::Plug *plug )
{
	updateStrikeThroughState( plug );
	if( ErrorGadget *e = errorGadget( /* createIfMissing = */ false ) )
	{
		e->removeError( plug );
		updateBadgeSpacer();
	}
}

void StandardNodeGadget::enter( Gadget *gadget )
{
	if( m_labelsVisibleOnHover )
	{
		for( StandardNodule::RecursiveIterator it( gadget  ); !it.done(); ++it )
		{
			(*it)->setLabelVisible( true );
		}
	}
}

void StandardNodeGadget::leave( Gadget *gadget )
{
	if( m_labelsVisibleOnHover )
	{
		applyNoduleLabelVisibilityMetadata();
	}
}

bool StandardNodeGadget::nodeEnter( GadgetPtr gadget, const ButtonEvent &event )
{
	if( !m_hovered )
	{
		m_hovered = true;
		dirty( DirtyType::Render );
	}
	return false;
}

bool StandardNodeGadget::nodeLeave( GadgetPtr gadget, const ButtonEvent &event )
{
	if( m_hovered )
	{
		m_hovered = false;
		dirty( DirtyType::Render );
	}
	return false;
}

bool StandardNodeGadget::dragEnter( GadgetPtr gadget, const DragDropEvent &event )
{
	// Accept the drag if there's something we can connect it to.
	if( closestDragDestination( event ) )
	{
		// Display the labels for all the compatible nodules so the
		// user can see their options.
		for( StandardNodule::RecursiveIterator it( this ); !it.done(); ++it )
		{
			(*it)->setLabelVisible( canConnect( event, it->get() ) );
		}
		return true;
	}

	return false;
}

bool StandardNodeGadget::dragMove( GadgetPtr gadget, const DragDropEvent &event )
{
	ConnectionCreator *closest = closestDragDestination( event );
	if( closest != m_dragDestination )
	{
		if( m_dragDestination )
		{
			m_dragDestination->setHighlighted( false );
		}
		m_dragDestination = closest;
		if( m_dragDestination )
		{
			if( ConnectionCreator *creator = IECore::runTimeCast<ConnectionCreator>( event.sourceGadget.get() ) )
			{
				V3f centre = V3f( 0 ) * m_dragDestination->fullTransform();
				centre = centre * creator->fullTransform().inverse();
				creator->updateDragEndPoint( centre, connectionTangent( m_dragDestination ) );
			}
			m_dragDestination->setHighlighted( true );
		}
	}
	return m_dragDestination;
}

bool StandardNodeGadget::dragLeave( GadgetPtr gadget, const DragDropEvent &event )
{
	if( !m_dragDestination )
	{
		return false;
	}

	if( m_dragDestination != event.destinationGadget )
	{
		m_dragDestination->setHighlighted( false );
		applyNoduleLabelVisibilityMetadata();
	}
	m_dragDestination = nullptr;

	return true;
}

bool StandardNodeGadget::drop( GadgetPtr gadget, const DragDropEvent &event )
{
	if( !m_dragDestination )
	{
		return false;
	}

	connect( event, m_dragDestination );

	m_dragDestination->setHighlighted( false );
	applyNoduleLabelVisibilityMetadata();

	m_dragDestination = nullptr;
	return true;
}

void StandardNodeGadget::noduleAdded( Nodule *nodule )
{
	if( auto standardNodule = IECore::runTimeCast<StandardNodule>( nodule ) )
	{
		IECore::ConstBoolDataPtr d = standardNodule->plug()->direction() == Plug::Direction::In ?
			Gaffer::Metadata::value<IECore::BoolData>( node(), g_inputNoduleLabelsVisibleKey ) :
			Gaffer::Metadata::value<IECore::BoolData>( node(), g_outputNoduleLabelsVisibleKey )
		;

		standardNodule->setLabelVisible( d ? d->readable() : false );
	}
}

ConnectionCreator *StandardNodeGadget::closestDragDestination( const DragDropEvent &event ) const
{
	if( event.buttons != DragDropEvent::Left )
	{
		// See comments in StandardNodule::dragEnter()
		return nullptr;
	}

	ConnectionCreator *result = nullptr;
	float maxDist = std::numeric_limits<float>::max();

	for( ConnectionCreator::RecursiveIterator it( this ); !it.done(); it++ )
	{
		if( !(*it)->getVisible() )
		{
			it.prune();
			continue;
		}
		if( !canConnect( event, it->get() ) )
		{
			continue;
		}

		const Box3f bound = (*it)->transformedBound( this );
		if( bound.isEmpty() )
		{
			continue;
		}

		const V3f closestPoint = closestPointOnBox( event.line.p0, bound );
		const float dist = ( closestPoint - event.line.p0 ).length2();
		if( dist < maxDist )
		{
			result = it->get();
			maxDist = dist;
		}
	}

	return result;
}

void StandardNodeGadget::nodeMetadataChanged( IECore::InternedString key )
{
	if( key == g_colorKey )
	{
		if( updateUserColor() )
		{
			dirty( DirtyType::Render );
		}
	}
	else if( key == g_accentColorKey )
	{
		if( updateAccentColor() )
		{
			dirty( DirtyType::Render );
		}
	}
	else if( key == g_minWidthKey )
	{
		updateMinWidth();
	}
	else if( key == g_paddingKey )
	{
		updatePadding();
	}
	else if( key == g_iconKey || key == g_iconScaleKey )
	{
		updateIcon();
	}
	else if( key == g_shapeKey )
	{
		if( updateShape() )
		{
			dirty( DirtyType::Render );
		}
	}
	else if( key == g_focusGadgetVisibleKey )
	{
		updateFocusGadgetVisibility();
	}
	else if( key == g_inputNoduleLabelsVisibleKey || key == g_outputNoduleLabelsVisibleKey )
	{
		applyNoduleLabelVisibilityMetadata();
	}
	else if( key == g_typeLabelVisibleKey )
	{
		updateDefaultContents();
	}
	else if( key == g_editingKey )
	{
		updateEditing();
	}
	else if( key == g_badgesKey )
	{
		updateBadges();
	}
}

bool StandardNodeGadget::updateUserColor()
{
	std::optional<Color3f> c;
	if( IECore::ConstColor3fDataPtr d = Metadata::value<IECore::Color3fData>( node(), g_colorKey ) )
	{
		c = d->readable();
	}

	if( c == m_userColor )
	{
		return false;
	}

	m_userColor = c;
	return true;
}

bool StandardNodeGadget::updateAccentColor()
{
	std::optional<Color3f> c;
	if( IECore::ConstColor3fDataPtr d = Metadata::value<IECore::Color3fData>( node(), g_accentColorKey ) )
	{
		c = d->readable();
	}

	if( c == m_accentColor )
	{
		return false;
	}

	m_accentColor = c;
	return true;
}

void StandardNodeGadget::updateMinWidth()
{
	float minWidth = g_defaultMinWidth;
	if( IECore::ConstFloatDataPtr d = Metadata::value<IECore::FloatData>( node(), g_minWidthKey ) )
	{
		minWidth = d->readable();
	}

	Gadget *contentsColumn = this->contentsColumn();
	const Box3f size( V3f( 0 ), V3f( minWidth, 0, 0 ) );
	contentsColumn->getChild<SpacerGadget>( 0 )->setSize( size );
	contentsColumn->getChild<SpacerGadget>( 2 )->setSize( size );
}

void StandardNodeGadget::updatePadding()
{
	float padding = 1.0f;
	if( IECore::ConstFloatDataPtr d = Metadata::value<IECore::FloatData>( node(), g_paddingKey ) )
	{
		padding = d->readable();
	}

	paddingRow()->setPadding( Box3f( V3f( -padding ), V3f( padding ) ) );
}

void StandardNodeGadget::updateStrikeThroughState( const Gaffer::Plug *dirtiedPlug )
{
	const BoolPlug *enabledPlug = nullptr;
	if( auto dependencyNode = IECore::runTimeCast<DependencyNode>( node() ) )
	{
		enabledPlug = dependencyNode->enabledPlug();
	}

	if( dirtiedPlug && dirtiedPlug != enabledPlug )
	{
		return;
	}

	StrikeThroughState strikeThroughState = StrikeThroughState::Invisible;
	if( enabledPlug )
	{
		if( hasStaticValue( enabledPlug ) )
		{
			// We can evaluate the `enabledPlug` value directly without
			// triggering a compute and blocking the UI while it completes.
			// This gives us the fastest update.
			if( !enabledPlug->getValue() )
			{
				strikeThroughState = StrikeThroughState::Static;
			}
		}
		else if( m_nodeEnabledInContextTracker ) // Node is tracked
		{
			// ContextTracker has computed the enabled state for us in
			// a background task.
			if( dirtiedPlug )
			{
				// Wait for async ContextTracker update, to avoid showing
				// a stale value in the meantime.
				return;
			}
			if( !*m_nodeEnabledInContextTracker )
			{
				strikeThroughState = StrikeThroughState::Dynamic;
			}
		}
		else
		{
			// State depends on a compute, and ContextTracker isn't tracking
			// this node. We don't want to hang the UI launching the compute,
			// and because the node isn't tracked, we don't even know what
			// context to perform it in anyway.
		}
	}

	if( strikeThroughState != m_strikeThroughState )
	{
		m_strikeThroughState = strikeThroughState;
		updateTextDimming();
		updateBadgeSpacer();
		dirty( DirtyType::Render );
	}
}

void StandardNodeGadget::updateEditing()
{
	bool editing = false;
	if( IECore::ConstBoolDataPtr d = Metadata::value<IECore::BoolData>( node(), g_editingKey ) )
	{
		editing = d->readable();
	}
	if( editing != m_editing )
	{
		m_editing = editing;
		dirty( DirtyType::RenderBound );
	}
}

void StandardNodeGadget::updateBadges()
{
	std::vector<std::string> badges;
	if( IECore::ConstStringVectorDataPtr d = Metadata::value<IECore::StringVectorData>( node(), g_badgesKey ) )
	{
		badges = d->readable();
	}
	if( badges != m_badges )
	{
		m_badges = std::move( badges );
		updateBadgeSpacer();
		dirty( DirtyType::Render );
	}
}

void StandardNodeGadget::updateBadgeSpacer()
{
	auto *spacer = paddingRow()->getChild<SpacerGadget>( 2 );
	if( !spacer )
	{
		return;
	}

	const Style *activeStyle = style() ? style() : Style::getDefaultStyle().get();
	const StandardStyle *standardStyle = IECore::runTimeCast<const StandardStyle>( activeStyle );
	const bool ringMode = standardStyle && standardStyle->getNodeHighlightMode() == StandardStyle::NodeHighlightMode::Ring;

	if( !ringMode || m_oval )
	{
		spacer->setSize( Box3f( V3f( 0 ), V3f( 0 ) ) );
		return;
	}

	const ErrorGadget *err = errorGadget();
	const bool hasError = err && err->hasErrors();
	size_t badgeCount = 0;
	if( hasError )
	{
		++badgeCount;
	}
	if( m_strikeThroughState != StrikeThroughState::Invisible )
	{
		++badgeCount;
	}
	for( const auto &badge : m_badges )
	{
		if( badge != "error" && badge != "bypass" )
		{
			++badgeCount;
		}
	}

	const bool isSubGraph = IECore::runTimeCast<const Gaffer::SubGraph>( node() ) != nullptr;
	size_t slots = std::min( badgeCount, size_t( 3 ) ) + ( badgeCount > 3 ? 1 : 0 ) + ( isSubGraph ? 1 : 0 );
	const float width = slots > 0 ? ( slots * 1.45f + 0.55f ) : 0.0f;
	spacer->setSize( Box3f( V3f( 0 ), V3f( width, 0.0f, 0.0f ) ) );
}

void StandardNodeGadget::updateIcon()
{
	float scale = 1.5f;
	if( IECore::ConstFloatDataPtr d = Metadata::value<IECore::FloatData>( node(), g_iconScaleKey ) )
	{
		scale = d->readable();
	}


	ImageGadgetPtr image;
	if( IECore::ConstStringDataPtr d = Metadata::value<IECore::StringData>( node(), g_iconKey ) )
	{
		try
		{
			image = new ImageGadget( d->readable() );
		}
		catch( const std::exception &e )
		{
			IECore::msg( IECore::Msg::Error, "StandardNodeGadget::updateIcon", e.what() );
		}
	}

	if( image )
	{
		image->setTransform( M44f().scale( V3f( scale ) / image->bound().size().y ) );
	}

	iconContainer()->setChild( image );
}

bool StandardNodeGadget::updateShape()
{
	bool oval = false;
	if( m_auxiliary )
	{
		oval = true;
	}
	else
	{
		if( IECore::ConstStringDataPtr s = Metadata::value<IECore::StringData>( node(), g_shapeKey ) )
		{
			oval = s->readable() == "oval";
		}
	}

	if( oval == m_oval )
	{
		return false;
	}
	m_oval = oval;
	static_cast<FocusGadget *>( m_focusGadget.get() )->setOval( oval );
	return true;
}

void StandardNodeGadget::updateFocusGadgetVisibility()
{
	auto d = Metadata::value<IECore::BoolData>( node(), g_focusGadgetVisibleKey );
	m_focusGadget->setVisible( !d || d->readable() );
}

void StandardNodeGadget::applyNoduleLabelVisibilityMetadata()
{
	bool inputVisible = false;
	if( IECore::ConstBoolDataPtr d = Gaffer::Metadata::value<IECore::BoolData>( node(), g_inputNoduleLabelsVisibleKey ) )
	{
		inputVisible = d->readable();
	}

	bool outputVisible = false;
	if( IECore::ConstBoolDataPtr d = Gaffer::Metadata::value<IECore::BoolData>( node(), g_outputNoduleLabelsVisibleKey ) )
	{
		outputVisible = d->readable();
	}

	for( StandardNodule::RecursiveIterator it( this ); !it.done(); ++it )
	{
		(*it)->setLabelVisible(
			(*it)->plug()->direction() == Plug::Direction::In ? inputVisible : outputVisible
		);
	}
}

StandardNodeGadget::ErrorGadget *StandardNodeGadget::errorGadget( bool createIfMissing )
{
	if( ErrorGadget *result = getChild<ErrorGadget>( g_errorGadgetName ) )
	{
		return result;
	}

	if( !createIfMissing )
	{
		return nullptr;
	}

	ErrorGadgetPtr g = new ErrorGadget;
	setChild( g_errorGadgetName, g );
	return g.get();
}

const StandardNodeGadget::ErrorGadget *StandardNodeGadget::errorGadget() const
{
	return getChild<ErrorGadget>( g_errorGadgetName );
}

void StandardNodeGadget::error( const Gaffer::Plug *plug, const Gaffer::Plug *source, const std::string &message )
{
	if( !refCount() )
	{
		// We're in the process of being constructed, and can't add a reference
		// to ourselves without causing a double delete. Just do nothing.
		return;
	}

	std::string header;
	if( source->node() == node() )
	{
		header = "Error on plug " + source->relativeName( node() );
	}
	else if( node()->isAncestorOf( source ) )
	{
		header = "Error on internal node " + source->node()->relativeName( node() );
	}
	else
	{
		header = "Error on upstream node " + source->node()->relativeName( source->ancestor<ScriptNode>() );
	}
	header = "# " + header + "\n\n";

	// We could be on any thread at this point, so we
	// use an idle callback to do the work of displaying the error
	// on the main thread. We _must_ use smart pointers for both
	// this and plug, because otherwise we have no guarantee that
	// they'll be alive later when the UI thread does its thing.
	ParallelAlgo::callOnUIThread( boost::bind( &StandardNodeGadget::displayError, StandardNodeGadgetPtr( this ), ConstPlugPtr( plug ), header + message ) );
}

void StandardNodeGadget::displayError( ConstPlugPtr plug, const std::string &message )
{
	// We need the const cast, because addError() needs non-const access to the plug
	// in order to be able to connect to its signals. The plug we were passed in
	// StandardNodeGadget::error() was const for a very good reason - we could be
	// on any thread so modifying the plug would be a big no-no. But now we're back
	// on the main thread, converting to non-const access is OK.
	errorGadget()->addError( boost::const_pointer_cast<Plug>( plug ), message );
	updateBadgeSpacer();
}
