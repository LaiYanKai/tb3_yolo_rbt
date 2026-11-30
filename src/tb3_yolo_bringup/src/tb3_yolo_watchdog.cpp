#include <iostream>
#include <iomanip>
#include <memory>
#include <chrono>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist_stamped.hpp"

using namespace std::chrono_literals; // required for using the chrono literals such as "ms" or "s"

class Watchdog : public rclcpp::Node
{

private:
    // Node Instance Properties =============================================================

    // Handles
    rclcpp::Subscription<geometry_msgs::msg::TwistStamped>::SharedPtr sub_cmd_vel_;
    rclcpp::Publisher<geometry_msgs::msg::TwistStamped>::SharedPtr pub_cmd_vel_;
    rclcpp::TimerBase::SharedPtr timer_;

    // Messages
    geometry_msgs::msg::TwistStamped msg_cmd_vel_;

    // Parameters
    double period_; // read only; written only in constructor

    // Other Instance Variables
    double target_time_;
    bool last_sent_;

public:
    explicit Watchdog(std::string node_name = "tb3_yolo_watchdog")
        : rclcpp::Node(node_name)
    {
        // Node Constructor =============================================================

        // Declare Parameters
        this->declare_parameter<double>("period", 0.5);

        // Get Parameters
        this->period_ = this->get_parameter("period").get_value<double>();

        // Path request subscriber
        this->sub_cmd_vel_ = this->create_subscription<geometry_msgs::msg::TwistStamped>(
            "cmd_vel",
            rclcpp::SensorDataQoS(),
            std::bind(&Watchdog::callbackSubCmdVel_, this, std::placeholders::_1));

        // Path publisher
        this->pub_cmd_vel_ = this->create_publisher<geometry_msgs::msg::TwistStamped>(
            "cmd_vel",
            rclcpp::ServicesQoS()); // must be stricter than SensorDataQoS

        // Timers:
        this->timer_ = this->create_timer(
            1s * this->period_,
            std::bind(&Watchdog::callbackTimer_, this));

        // Instance Variables
        this->target_time_ = this->period_; // to begin sending stop
        this->last_sent_ = false;
        // twiststamped is zero initialized.
    }

private:
    // Callbacks =============================================================

    // cmd_vel subscriber callback
    void callbackSubCmdVel_(geometry_msgs::msg::TwistStamped::SharedPtr msg)
    {
        if (msg->header.stamp.sec > this->msg_cmd_vel_.header.stamp.sec || 
                (msg->header.stamp.sec == this->msg_cmd_vel_.header.stamp.sec 
                && msg->header.stamp.nanosec > this->msg_cmd_vel_.header.stamp.nanosec)
            )
        {
            // reset the flag and time
            this->last_sent_ = false;
            this->target_time_ = this->get_clock()->now().seconds() + this->period_;
        }
        // RCLCPP_INFO(this->get_logger(), "sub(%d.%d) inst(%d.%d) flag(%d) target(%lf)", 
        //     msg->header.stamp.sec,
        //     msg->header.stamp.nanosec,
        //     this->msg_cmd_vel_.header.stamp.sec,
        //     this->msg_cmd_vel_.header.stamp.nanosec,
        //     this->last_sent_,
        //     this->target_time_
        // );
    }

    // runs the watchdog at regular intervals
    void callbackTimer_()
    {
        if (!this->last_sent_ && this->get_clock()->now().seconds() > this->target_time_)
        {
            // reset the flag and time
            this->last_sent_ = true;
            this->target_time_ = this->get_clock()->now().seconds() + this->period_;

            // publish stop message
            this->msg_cmd_vel_.header.stamp = this->get_clock()->now();
            this->pub_cmd_vel_->publish(this->msg_cmd_vel_);

            RCLCPP_INFO_STREAM(this->get_logger(), "Published Stop Cmd Vel");
        }
    }

};

// Main Boiler Plate =============================================================
int main(int argc, char *argv[])
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<Watchdog>());
    rclcpp::shutdown();
    return 0;
}