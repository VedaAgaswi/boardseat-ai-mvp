<?php
/**
 * Plugin Name: Mentor Connect
 * Description: Platform for retired employees to mentor startups with social features.
 * Version: 0.1.0
 * Author: BoardSeat AI MVP
 */

if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

class Mentor_Connect {
    public function __construct() {
        add_action( 'init', array( $this, 'register_post_types' ) );
        add_action( 'init', array( $this, 'handle_forms' ) );
        add_action( 'wp_enqueue_scripts', array( $this, 'enqueue_assets' ) );
        add_shortcode( 'mentor_signup_form', array( $this, 'mentor_signup_form' ) );
        add_shortcode( 'startup_signup_form', array( $this, 'startup_signup_form' ) );
        add_shortcode( 'mentor_chat', array( $this, 'chat_interface' ) );
        add_shortcode( 'mentor_updates', array( $this, 'updates_interface' ) );
        add_action( 'rest_api_init', array( $this, 'register_rest_routes' ) );
    }

    public function register_post_types() {
        register_post_type( 'mentor_profile', array(
            'labels' => array('name' => 'Mentors'),
            'public' => false,
            'show_ui' => true,
            'supports' => array( 'title', 'editor', 'author', 'thumbnail' )
        ) );
        register_post_type( 'startup_profile', array(
            'labels' => array('name' => 'Startups'),
            'public' => false,
            'show_ui' => true,
            'supports' => array( 'title', 'editor', 'author', 'thumbnail' )
        ) );
        register_post_type( 'mc_message', array(
            'public' => false,
            'show_ui' => false,
            'supports' => array( 'editor', 'author' )
        ) );
        register_post_type( 'mc_update', array(
            'labels' => array('name' => 'Updates'),
            'public' => true,
            'supports' => array( 'title', 'editor', 'author', 'thumbnail', 'comments' )
        ) );
    }

    public function enqueue_assets() {
        wp_enqueue_script( 'mentor-connect', plugin_dir_url( __FILE__ ) . 'mentor-connect.js', array( 'jquery' ), '0.1.0', true );
        wp_localize_script( 'mentor-connect', 'MentorConnect', array(
            'rest' => esc_url_raw( rest_url( 'mentor-connect/v1/' ) ),
            'nonce' => wp_create_nonce( 'wp_rest' ),
            'current_user' => get_current_user_id()
        ) );
        wp_enqueue_style( 'mentor-connect-style', plugin_dir_url( __FILE__ ) . 'mentor-connect.css' );
    }

    public function mentor_signup_form() {
        if ( ! is_user_logged_in() ) {
            return '<p>Please log in to register as a mentor.</p>';
        }
        $html = '<form method="post" enctype="multipart/form-data">';
        $html .= '<p><input type="text" name="mc_mentor_name" placeholder="Full Name" required></p>';
        $html .= '<p><input type="file" name="mc_resume" accept="application/pdf,application/msword" /></p>';
        $html .= '<p><input type="file" name="mc_photo" accept="image/*" /></p>';
        $html .= wp_nonce_field( 'mc_mentor_signup', 'mc_mentor_nonce', true, false );
        $html .= '<p><input type="submit" name="mc_mentor_submit" value="Register"></p>';
        $html .= '</form>';
        return $html;
    }

    public function startup_signup_form() {
        if ( ! is_user_logged_in() ) {
            return '<p>Please log in to register your startup.</p>';
        }
        $html = '<form method="post" enctype="multipart/form-data">';
        $html .= '<p><input type="text" name="mc_startup_name" placeholder="Startup Name" required></p>';
        $html .= '<p><textarea name="mc_startup_desc" placeholder="Description"></textarea></p>';
        $html .= '<p><input type="file" name="mc_pitch" accept="application/pdf,application/msword" /></p>';
        $html .= wp_nonce_field( 'mc_startup_signup', 'mc_startup_nonce', true, false );
        $html .= '<p><input type="submit" name="mc_startup_submit" value="Register"></p>';
        $html .= '</form>';
        return $html;
    }

    public function handle_forms() {
        if ( isset( $_POST['mc_mentor_submit'] ) && isset( $_POST['mc_mentor_nonce'] ) && wp_verify_nonce( $_POST['mc_mentor_nonce'], 'mc_mentor_signup' ) ) {
            $mentor_id = wp_insert_post( array(
                'post_type' => 'mentor_profile',
                'post_title' => sanitize_text_field( $_POST['mc_mentor_name'] ),
                'post_status' => 'publish',
                'post_author' => get_current_user_id()
            ) );
            if ( ! empty( $_FILES['mc_resume']['name'] ) ) {
                media_handle_upload( 'mc_resume', $mentor_id );
            }
            if ( ! empty( $_FILES['mc_photo']['name'] ) ) {
                media_handle_upload( 'mc_photo', $mentor_id );
            }
        }

        if ( isset( $_POST['mc_startup_submit'] ) && isset( $_POST['mc_startup_nonce'] ) && wp_verify_nonce( $_POST['mc_startup_nonce'], 'mc_startup_signup' ) ) {
            $startup_id = wp_insert_post( array(
                'post_type' => 'startup_profile',
                'post_title' => sanitize_text_field( $_POST['mc_startup_name'] ),
                'post_content' => sanitize_textarea_field( $_POST['mc_startup_desc'] ),
                'post_status' => 'publish',
                'post_author' => get_current_user_id()
            ) );
            if ( ! empty( $_FILES['mc_pitch']['name'] ) ) {
                media_handle_upload( 'mc_pitch', $startup_id );
            }
        }
    }

    public function chat_interface( $atts ) {
        if ( ! is_user_logged_in() ) {
            return '<p>Please log in to chat.</p>';
        }
        $other = isset( $atts['user'] ) ? intval( $atts['user'] ) : 0;
        $html  = '<div id="mc-chat"><div id="mc-messages"></div>';
        $html .= '<textarea id="mc-new-message"></textarea>';
        $html .= '<button id="mc-send">Send</button></div>';
        $html .= '<script>var mcChatUser=' . esc_js( $other ) . ';</script>';
        return $html;
    }

    public function updates_interface() {
        if ( ! is_user_logged_in() ) {
            return '<p>Please log in to post updates.</p>';
        }
        $html = '<form method="post" id="mc-update-form">';
        $html .= '<p><textarea name="mc_update_content" placeholder="Share an update" required></textarea></p>';
        $html .= '<p><input type="submit" name="mc_update_submit" value="Post"></p>';
        $html .= wp_nonce_field( 'mc_post_update', 'mc_update_nonce', true, false );
        $html .= '</form>';
        $html .= '<div id="mc-updates-list"></div>';
        return $html;
    }

    public function register_rest_routes() {
        register_rest_route( 'mentor-connect/v1', '/messages', array(
            'methods'  => 'POST',
            'callback' => array( $this, 'send_message' ),
            'permission_callback' => function() { return is_user_logged_in(); }
        ) );
        register_rest_route( 'mentor-connect/v1', '/messages/(?P<user_id>\d+)', array(
            'methods'  => 'GET',
            'callback' => array( $this, 'get_messages' ),
            'permission_callback' => function() { return is_user_logged_in(); }
        ) );
        register_rest_route( 'mentor-connect/v1', '/updates', array(
            'methods'  => 'POST',
            'callback' => array( $this, 'post_update' ),
            'permission_callback' => function() { return is_user_logged_in(); }
        ) );
        register_rest_route( 'mentor-connect/v1', '/like/(?P<id>\d+)', array(
            'methods'  => 'POST',
            'callback' => array( $this, 'like_update' ),
            'permission_callback' => function() { return is_user_logged_in(); }
        ) );
        register_rest_route( 'mentor-connect/v1', '/updates', array(
            'methods'  => 'GET',
            'callback' => array( $this, 'get_updates' ),
            'permission_callback' => function() { return is_user_logged_in(); }
        ) );
    }

    public function send_message( $request ) {
        $sender   = get_current_user_id();
        $receiver = intval( $request['receiver'] );
        $content  = sanitize_text_field( $request['content'] );
        $msg_id   = wp_insert_post( array(
            'post_type'   => 'mc_message',
            'post_status' => 'private',
            'post_author' => $sender,
            'post_content'=> $content,
            'post_title'  => 'msg'
        ) );
        update_post_meta( $msg_id, 'receiver', $receiver );
        return array( 'success' => true );
    }

    public function get_messages( $request ) {
        $current = get_current_user_id();
        $other   = intval( $request['user_id'] );
        $args    = array(
            'post_type'   => 'mc_message',
            'post_status' => 'private',
            'numberposts' => -1,
            'author__in'  => array( $current, $other ),
            'meta_query'  => array(
                array(
                    'key'   => 'receiver',
                    'value' => array( $current, $other ),
                    'compare' => 'IN'
                )
            ),
            'orderby' => 'ID',
            'order'   => 'ASC'
        );
        $msgs = get_posts( $args );
        $out  = array();
        foreach ( $msgs as $m ) {
            $out[] = array(
                'id'      => $m->ID,
                'author'  => $m->post_author,
                'content' => $m->post_content,
                'receiver'=> get_post_meta( $m->ID, 'receiver', true ),
                'date'    => $m->post_date
            );
        }
        return $out;
    }

    public function post_update( $request ) {
        $author  = get_current_user_id();
        $content = sanitize_text_field( $request['content'] );
        $update_id = wp_insert_post( array(
            'post_type'   => 'mc_update',
            'post_status' => 'publish',
            'post_author' => $author,
            'post_content'=> $content,
            'post_title'  => 'update'
        ) );
        return array( 'id' => $update_id );
    }

    public function get_updates() {
        $updates = get_posts( array(
            'post_type' => 'mc_update',
            'numberposts' => 20,
            'orderby' => 'date',
            'order' => 'DESC'
        ) );
        $out = array();
        foreach ( $updates as $u ) {
            $out[] = array(
                'id'      => $u->ID,
                'author'  => get_the_author_meta( 'display_name', $u->post_author ),
                'content' => apply_filters( 'the_content', $u->post_content ),
                'likes'   => intval( get_post_meta( $u->ID, 'mc_likes', true ) )
            );
        }
        return $out;
    }

    public function like_update( $request ) {
        $id    = intval( $request['id'] );
        $likes = intval( get_post_meta( $id, 'mc_likes', true ) );
        $likes++;
        update_post_meta( $id, 'mc_likes', $likes );
        return array( 'likes' => $likes );
    }
}

new Mentor_Connect();
